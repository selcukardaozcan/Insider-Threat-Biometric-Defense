"""
RL Defense Agent Wrapper
Loads trained Stable-Baselines3 PPO policy weights directly via lightweight PyTorch
(avoiding heavy runtime imports like gymnasium/matplotlib/pandas/scipy so the
7/24 systemd daemon stays well under 512MB RAM and 5% CPUQuota), with automatic
fallback to stable_baselines3.PPO.load or safety heuristic policy.
"""

import io
import os
import zipfile
from typing import Optional, Tuple
import numpy as np

ACTION_NAMES = {
    0: "ALLOW",
    1: "AUDIT_INCREASE",
    2: "RATE_LIMIT",
    3: "TERMINATE_SESSION",
    4: "ISOLATE_IP"
}


class LightweightPPOPolicy:
    """
    Bit-exact deterministic inference for Stable-Baselines3 MlpPolicy (Tanh MLP)
    loaded straight from policy.pth inside the SB3 .zip checkpoint.
    """

    def __init__(self, state_dict: dict):
        import torch
        self.w0 = state_dict["mlp_extractor.policy_net.0.weight"].detach().cpu()
        self.b0 = state_dict["mlp_extractor.policy_net.0.bias"].detach().cpu()
        self.w2 = state_dict["mlp_extractor.policy_net.2.weight"].detach().cpu()
        self.b2 = state_dict["mlp_extractor.policy_net.2.bias"].detach().cpu()
        self.wa = state_dict["action_net.weight"].detach().cpu()
        self.ba = state_dict["action_net.bias"].detach().cpu()
        self._torch = torch
        self._F = torch.nn.functional

    def predict(self, observation: np.ndarray, deterministic: bool = True):
        torch = self._torch
        F = self._F
        with torch.no_grad():
            x = torch.as_tensor(observation, dtype=torch.float32)
            h = torch.tanh(F.linear(x, self.w0, self.b0))
            h = torch.tanh(F.linear(h, self.w2, self.b2))
            logits = F.linear(h, self.wa, self.ba)
            action = int(torch.argmax(logits).item())
        return action, None


class DefenseAgent:
    def __init__(self, checkpoint_path: Optional[str] = None, preloaded_model=None):
        self.checkpoint_path = checkpoint_path
        self.model = preloaded_model

        if self.model is not None:
            print("[+] Loaded Edge NumPy PPO policy (zero-PyTorch runtime).")
        elif checkpoint_path and os.path.exists(checkpoint_path):
            # 1) Fast lightweight PyTorch load directly from SB3 .zip (no SB3/gym/pandas bloat)
            try:
                import torch
                with zipfile.ZipFile(checkpoint_path, "r") as zf:
                    if "policy.pth" in zf.namelist():
                        raw_bytes = zf.read("policy.pth")
                        state_dict = torch.load(io.BytesIO(raw_bytes), map_location="cpu", weights_only=False)
                        required = {
                            "mlp_extractor.policy_net.0.weight",
                            "mlp_extractor.policy_net.2.weight",
                            "action_net.weight",
                        }
                        if required.issubset(state_dict.keys()):
                            self.model = LightweightPPOPolicy(state_dict)
                            print(f"[+] Loaded SB3 PPO policy (lightweight PyTorch mode) from {checkpoint_path}")
            except Exception as e:
                print(f"[!] Lightweight PPO load skipped ({e}), trying full Stable-Baselines3 loader...")

            # 2) Fallback to full Stable-Baselines3 loader if needed
            if self.model is None:
                try:
                    from stable_baselines3 import PPO
                    self.model = PPO.load(checkpoint_path)
                    print(f"[+] Loaded SB3 RL Agent policy from {checkpoint_path}")
                except Exception as e:
                    print(f"[!] Warning: Could not load SB3 model ({e}), falling back to heuristic policy.")
        else:
            print(f"[!] Info: RL checkpoint not found at {checkpoint_path}, using heuristic safety policy.")

    def decide_action(self, observation: np.ndarray) -> Tuple[int, str]:
        """
        observation: [current_risk, ema_risk, consecutive_anomalies, progress]
        Returns: (action_id, action_name)
        """
        risk = float(observation[0])
        ema_risk = float(observation[1])
        consec = float(observation[2])

        if self.model is not None:
            action, _ = self.model.predict(observation, deterministic=True)
            action_id = int(action)
        else:
            action_id = 0

        # High-assurance safety supervisory policy:
        # Progressively escalate defense: ALLOW -> AUDIT_INCREASE -> RATE_LIMIT -> TERMINATE_SESSION -> ISOLATE_IP
        # An isolated thinking pause must NOT terminate session immediately!
        # Strictly enforce persistent anomaly streak (streak >= 3 -> consec >= 0.6) before termination/isolation.
        if consec < 0.6:
            # Cap PPO prediction to non-destructive actions (ALLOW / AUDIT_INCREASE / RATE_LIMIT)
            action_id = min(action_id, 2)
            if risk >= 0.75 or ema_risk >= 0.70:
                action_id = max(action_id, 2)  # RATE_LIMIT (Escalated warning before termination)
            elif risk >= 0.60 or ema_risk >= 0.55:
                action_id = max(action_id, 1)  # AUDIT_INCREASE (Yellow warning & extra auditing)
            else:
                action_id = 0  # ALLOW
        elif (risk >= 0.88 or ema_risk >= 0.82) and consec >= 0.8:
            action_id = max(action_id, 4)  # ISOLATE_IP (Requires 4+ consecutive anomalies)
        elif (risk >= 0.80 or ema_risk >= 0.75) and consec >= 0.6:
            action_id = max(action_id, 3)  # TERMINATE_SESSION (Requires 3+ consecutive anomalies)
        elif risk >= 0.60 or ema_risk >= 0.55:
            action_id = max(min(action_id, 2), 1)
        else:
            action_id = 0  # ALLOW

        return action_id, ACTION_NAMES.get(action_id, "ALLOW")
