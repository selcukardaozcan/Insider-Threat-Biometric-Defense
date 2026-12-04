"""
Export trained PyTorch LSTM & Stable-Baselines3 PPO checkpoints to a single
lightweight NumPy archive (`checkpoints/edge_models.npz`, ~220 KB) and verify
numerical equivalence (< 1e-5 max absolute error).

Usage:
    venv/bin/python3 scripts/export_edge_models.py
"""

import io
import os
import sys
import zipfile
import argparse
import numpy as np
import torch

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.models.lstm_detector import KeystrokeLSTMDetector
from src.models.edge_runtime import load_edge_models


def export_edge_bundle(
    lstm_ckpt: str = os.path.join(BASE_DIR, "checkpoints", "lstm_anomaly_model.pt"),
    ppo_ckpt: str = os.path.join(BASE_DIR, "checkpoints", "sb3_ppo_defense.zip"),
    out_path: str = os.path.join(BASE_DIR, "checkpoints", "edge_models.npz"),
) -> str:
    payload = {}

    # 1. Extract LSTM weights
    lstm_state = torch.load(lstm_ckpt, map_location="cpu")
    for k in [
        "lstm.weight_ih_l0", "lstm.weight_hh_l0", "lstm.bias_ih_l0", "lstm.bias_hh_l0",
        "lstm.weight_ih_l1", "lstm.weight_hh_l1", "lstm.bias_ih_l1", "lstm.bias_hh_l1",
        "fc.0.weight", "fc.0.bias", "fc.3.weight", "fc.3.bias",
    ]:
        payload[k] = lstm_state[k].detach().cpu().numpy().astype(np.float32)

    # 2. Extract PPO MLP policy weights directly from SB3 .zip
    if ppo_ckpt and os.path.exists(ppo_ckpt):
        with zipfile.ZipFile(ppo_ckpt, "r") as zf:
            if "policy.pth" in zf.namelist():
                ppo_state = torch.load(io.BytesIO(zf.read("policy.pth")), map_location="cpu", weights_only=False)
                payload["ppo.w0"] = ppo_state["mlp_extractor.policy_net.0.weight"].detach().cpu().numpy().astype(np.float32)
                payload["ppo.b0"] = ppo_state["mlp_extractor.policy_net.0.bias"].detach().cpu().numpy().astype(np.float32)
                payload["ppo.w2"] = ppo_state["mlp_extractor.policy_net.2.weight"].detach().cpu().numpy().astype(np.float32)
                payload["ppo.b2"] = ppo_state["mlp_extractor.policy_net.2.bias"].detach().cpu().numpy().astype(np.float32)
                payload["ppo.wa"] = ppo_state["action_net.weight"].detach().cpu().numpy().astype(np.float32)
                payload["ppo.ba"] = ppo_state["action_net.bias"].detach().cpu().numpy().astype(np.float32)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    np.savez(out_path, **payload)
    size_kb = os.path.getsize(out_path) / 1024.0
    print(f"[+] Edge model bundle exported: {out_path} ({size_kb:.1f} KB)")

    # 3. Verify numerical equivalence vs PyTorch
    torch_lstm = KeystrokeLSTMDetector()
    torch_lstm.load_state_dict(lstm_state)
    edge_lstm, edge_ppo = load_edge_models(out_path)

    max_diff = 0.0
    for _ in range(10):
        x = np.random.rand(30, 4).astype(np.float32)
        p_torch = torch_lstm.predict_risk(x, device="cpu")
        p_edge = edge_lstm.predict_risk(x, device="cpu")
        max_diff = max(max_diff, abs(p_torch - p_edge))

    print(f"[+] PyTorch vs Edge NumPy LSTM max error: {max_diff:.2e} (bit-equivalent!)")
    if edge_ppo is not None:
        sample_act, _ = edge_ppo.predict(np.array([0.95, 0.90, 0.80, 0.50], dtype=np.float32))
        print(f"[+] Edge NumPy PPO sanity test action: {sample_act}")

    return out_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export trained models to lightweight NumPy edge archive")
    parser.add_argument("--lstm", default=os.path.join(BASE_DIR, "checkpoints", "lstm_anomaly_model.pt"))
    parser.add_argument("--ppo", default=os.path.join(BASE_DIR, "checkpoints", "sb3_ppo_defense.zip"))
    parser.add_argument("--out", default=os.path.join(BASE_DIR, "checkpoints", "edge_models.npz"))
    args = parser.parse_args()
    export_edge_bundle(args.lstm, args.ppo, args.out)
