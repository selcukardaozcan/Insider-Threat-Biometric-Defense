"""
Automated Unit & Integration Test Suite (pytest)
Covers core safety invariants, edge inference equivalence, multi-session
isolation, firewall protections, and Wazuh SIEM schema compliance.

Run:
    venv/bin/pytest -v tests/
"""

import os
import sys
import json
import tempfile
import numpy as np
import pytest

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.feature_extraction.extractor import FeatureExtractor, SessionBuffer
from src.rl_agent.agent import DefenseAgent
from src.defense.firewall import FirewallManager
from src.defense.session_manager import SessionManager
from src.logging_siem.wazuh_logger import WazuhLogger


def test_feature_extractor_buffering_and_shape():
    ext = FeatureExtractor(window_size=30, min_keys=8)
    ts = 1000.0
    for i in range(7):
        ts += 140.0
        res = ext.process_event({"session_id": "s1", "flight_time_ms": 140.0, "timestamp_ms": ts})
        assert res is None, "Must wait until min_keys=8 before emitting features"

    ts += 140.0
    feat = ext.process_event({"session_id": "s1", "flight_time_ms": 140.0, "timestamp_ms": ts})
    assert feat is not None
    assert feat.shape == (30, 4)
    assert feat.dtype == np.float32


def test_thinking_pause_cap_prevents_outlier_explosion():
    buf = SessionBuffer(window_size=30)
    ts = 1000.0
    flights = [150.0, 160.0, 145.0, 9500.0, 155.0, 170.0, 140.0, 165.0]
    for f in flights:
        ts += f
        buf.append(flight_time_ms=f, timestamp_ms=ts)
    feat = buf.extract_features(min_keys=8)
    assert feat is not None
    # 9500ms thinking pause must be capped to 1200ms -> norm_flight = 1200/500 = 2.4 (NOT 5.0)
    assert np.isclose(feat[3, 0], 1200.0 / 500.0, atol=1e-4)
    # Pause flag must NOT trigger on > 5000ms single idle thinking pause
    assert feat[3, 3] == 0.0


def test_defense_agent_strict_streak_guard():
    """
    Safety invariant: Even if PPO predicts action 3 or 4, streak < 3 (consec < 0.6)
    MUST NEVER allow TERMINATE_SESSION (3) or ISOLATE_IP (4).
    """
    class AggressiveMockPPO:
        def predict(self, obs, deterministic=True):
            return 4, None  # Always tries ISOLATE_IP

    agent = DefenseAgent(preloaded_model=AggressiveMockPPO())

    # Streak 1 & 2 -> capped to non-destructive (<= 2)
    act1, name1 = agent.decide_action(np.array([0.98, 0.95, 0.2, 0.5], dtype=np.float32))
    act2, name2 = agent.decide_action(np.array([0.98, 0.95, 0.4, 0.5], dtype=np.float32))
    assert act1 <= 2 and name1 in ("ALLOW", "AUDIT_INCREASE", "RATE_LIMIT")
    assert act2 <= 2 and name2 in ("ALLOW", "AUDIT_INCREASE", "RATE_LIMIT")

    # Streak 3 -> TERMINATE_SESSION
    act3, name3 = agent.decide_action(np.array([0.95, 0.85, 0.6, 0.5], dtype=np.float32))
    assert act3 >= 3 and name3 in ("TERMINATE_SESSION", "ISOLATE_IP")

    # Streak 4 -> ISOLATE_IP
    act4, name4 = agent.decide_action(np.array([0.95, 0.90, 0.8, 0.5], dtype=np.float32))
    assert act4 == 4 and name4 == "ISOLATE_IP"

    # Normal low risk -> ALLOW
    act_ok, name_ok = agent.decide_action(np.array([0.10, 0.12, 0.0, 0.5], dtype=np.float32))
    assert act_ok == 0 and name_ok == "ALLOW"


def test_firewall_loopback_protection_and_deduplication():
    import time
    fw = FirewallManager(backend="iptables", chain="INSIDER_DEFENSE", whitelist_ips=["198.51.100.10"], block_duration_minutes=0.005)
    fw.is_linux = False  # Mock mode for unit test safety

    assert fw.block_ip("127.0.0.1") is False
    assert fw.block_ip("localhost") is False
    assert fw.block_ip("::1") is False
    # Whitelisted VPS admin IP must NEVER be blocked
    assert fw.block_ip("198.51.100.10") is False

    assert fw.block_ip("203.0.113.45") is True
    assert "203.0.113.45" in fw.blocked_ips
    # Second call should deduplicate cleanly
    assert fw.block_ip("203.0.113.45") is True
    assert len(fw.blocked_ips) == 1

    # Verify automatic TTL unblocking (0.005 min = 0.3s)
    time.sleep(0.5)
    assert "203.0.113.45" not in fw.blocked_ips


def test_orchestrator_multi_user_profile_routing_and_hot_reload():
    import shutil
    edge_npz = os.path.join(BASE_DIR, "checkpoints", "edge_models.npz")
    if not os.path.exists(edge_npz):
        pytest.skip("edge_models.npz not present in workspace")

    from src.defense.orchestrator import DefenseOrchestrator
    with tempfile.TemporaryDirectory() as tmpdir:
        orch = DefenseOrchestrator(config_path=os.path.join(BASE_DIR, "config", "config.yaml"))
        orch.profiles_dir = tmpdir
        orch.user_models.clear()

        # Unknown user falls back to default
        _, label_default = orch._get_model_for_user("unregistered_user")
        assert label_default == "default"

        # Drop a new profile dynamically -> orchestrator must hot-reload without restart
        dst = os.path.join(tmpdir, "tester_ali.npz")
        shutil.copy2(edge_npz, dst)
        model_ali, label_ali = orch._get_model_for_user("tester_ali")
        assert label_ali == "profile:tester_ali"
        assert model_ali is not None


def test_session_manager_dead_pid_does_not_fallback_kill_siblings(monkeypatch):
    mgr = SessionManager()
    mgr.is_linux = True

    pkill_called = {"called": False}

    def fake_kill(pid, sig):
        raise ProcessLookupError("No such process")

    def fake_run(*args, **kwargs):
        pkill_called["called"] = True

    monkeypatch.setattr("os.kill", fake_kill)
    monkeypatch.setattr("subprocess.run", fake_run)

    # Already-dead session PID must return True WITHOUT invoking broad pkill -u
    result = mgr.terminate_session("sess_ardaozcan_999999", username="ardaozcan")
    assert result is True
    assert pkill_called["called"] is False


def test_wazuh_logger_suricata_safe_json_schema():
    with tempfile.TemporaryDirectory() as tmpdir:
        log_path = os.path.join(tmpdir, "alerts.json")
        logger = WazuhLogger(log_file=log_path, socket_path="")
        logger.log_event(
            event_type="anomaly_detected",
            user="ardaozcan",
            session_id="sess_ardaozcan_1234",
            src_ip="10.0.2.2",
            risk_score=0.9991,
            action_taken="ISOLATE_IP",
            latency_ms=4.94,
            extra={"action_id": 4, "streak": 4, "ema_risk": 0.9991},
        )
        with open(log_path, "r", encoding="utf-8") as f:
            rec = json.loads(f.readline())

        assert rec["component"] == "insider_defense"
        # Must use defense_event (NOT event_type) to avoid Wazuh Suricata rule 86600 collision
        assert rec["defense_event"] == "anomaly_detected"
        assert "event_type" not in rec
        assert rec["action_taken"] == "ISOLATE_IP"
        assert rec["latency_ms"] == 4.94


def test_edge_numpy_vs_pytorch_bit_equivalence():
    edge_npz = os.path.join(BASE_DIR, "checkpoints", "edge_models.npz")
    lstm_pt = os.path.join(BASE_DIR, "checkpoints", "lstm_anomaly_model.pt")
    if not (os.path.exists(edge_npz) and os.path.exists(lstm_pt)):
        pytest.skip("Model checkpoints not present in workspace")

    torch = pytest.importorskip("torch")
    from src.models.edge_runtime import load_edge_models
    from src.models.lstm_detector import KeystrokeLSTMDetector

    edge_lstm, _ = load_edge_models(edge_npz)
    torch_lstm = KeystrokeLSTMDetector()
    torch_lstm.load_state_dict(torch.load(lstm_pt, map_location="cpu"))

    np.random.seed(7)
    max_diff = 0.0
    for _ in range(15):
        seq = np.random.rand(30, 4).astype(np.float32)
        diff = abs(edge_lstm.predict_risk(seq) - torch_lstm.predict_risk(seq))
        max_diff = max(max_diff, diff)

    assert max_diff < 1e-5, f"Edge NumPy diverged from PyTorch by {max_diff}"
