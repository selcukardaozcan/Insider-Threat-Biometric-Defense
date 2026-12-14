"""
Automated FastAPI & RBAC Security Test Suite for SENTINEL-AI SOC Web Console.
Verifies:
  - Unauthenticated requests are rejected with 401
  - SOC Analyst role (read-only) can view telemetry but gets 403 on write/mitigation endpoints
  - Security Engineer role (admin) can block/unblock IPs, manage whitelist, and hot-reload config.yaml
  - Loopback protection & invalid IP rejection (400)
"""

import json
import os
import sys
import tempfile

import pytest
import yaml

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

fastapi = pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402
from src.web.app import create_app  # noqa: E402


def _make_test_client(tmpdir: str) -> TestClient:
    cfg_path = os.path.join(tmpdir, "config.yaml")
    alerts_path = os.path.join(tmpdir, "alerts.json")
    users_path = os.path.join(tmpdir, "web_users.json")

    with open(cfg_path, "w", encoding="utf-8") as f:
        yaml.safe_dump({
            "system": {"defense_mode": "autonomous", "unenrolled_policy": "monitor"},
            "sensor": {"min_keystrokes_for_inference": 8, "session_timeout_seconds": 300},
            "feature_extraction": {"window_size": 30, "thinking_pause_ms": 2000, "thinking_pause_cap_ms": 1200},
            "model": {"anomaly_threshold": 0.75},
            "reinforcement_learning": {"terminate_threshold": 0.80, "min_streak_for_terminate": 3},
            "firewall": {"backend": "iptables", "chain": "INSIDER_DEFENSE", "whitelist_ips": ["127.0.0.1", "::1"], "block_duration_minutes": 15},
            "wazuh": {"log_file": alerts_path, "socket_path": ""},
        }, f)

    sample_events = [
        {
            "timestamp": "2026-12-09T14:00:01+0300",
            "component": "insider_defense",
            "defense_event": "keystroke_analysis",
            "user": "ardaozcan",
            "session_id": "sess_ardaozcan_4001",
            "src_ip": "10.0.2.2",
            "risk_score": 0.08,
            "action_taken": "ALLOW",
            "latency_ms": 4.2,
            "extra": {"ema_risk": 0.08, "streak": 0, "profile": "profile:ardaozcan", "flight_time_ms": 145.0},
        },
        {
            "timestamp": "2026-12-09T14:00:05+0300",
            "component": "insider_defense",
            "defense_event": "anomaly_detected",
            "user": "ardaozcan",
            "session_id": "sess_ardaozcan_4001",
            "src_ip": "198.51.100.88",
            "risk_score": 0.992,
            "action_taken": "TERMINATE_SESSION",
            "latency_ms": 6.1,
            "extra": {"ema_risk": 0.85, "streak": 3, "profile": "profile:ardaozcan", "flight_time_ms": 18.0},
        },
    ]
    with open(alerts_path, "w", encoding="utf-8") as f:
        for ev in sample_events:
            f.write(json.dumps(ev) + "\n")

    app = create_app(base_dir=tmpdir, config_path=cfg_path, alerts_file=alerts_path, users_file=users_path)
    app.state.bridge.firewall.is_linux = False  # safe dry-run firewall for unit tests
    return TestClient(app)


def test_web_unauthenticated_blocked_and_static_served():
    with tempfile.TemporaryDirectory() as tmpdir:
        client = _make_test_client(tmpdir)
        assert client.get("/").status_code == 200
        assert client.get("/static/app.js").status_code == 200
        assert client.get("/static/style.css").status_code == 200

        # Protected APIs require auth
        assert client.get("/api/overview").status_code == 401
        assert client.get("/api/policy").status_code == 401
        assert client.post("/api/firewall/block", json={"ip": "203.0.113.5"}).status_code == 401


def test_web_rbac_analyst_read_only_vs_engineer_full_control():
    with tempfile.TemporaryDirectory() as tmpdir:
        client = _make_test_client(tmpdir)

        # 1. Login as read-only SOC Analyst
        r_login = client.post("/api/auth/login", json={"username": "analyst", "password": "sentinel-analyst"})
        assert r_login.status_code == 200
        assert r_login.json()["user"]["role"] == "analyst"

        # Read telemetry works
        ov = client.get("/api/overview")
        assert ov.status_code == 200
        data = ov.json()
        assert data["kpis"]["total_events"] == 2
        assert data["kpis"]["terminations"] == 1
        assert len(data["sessions"]) == 1

        trace = client.get("/api/sessions/sess_ardaozcan_4001")
        assert trace.status_code == 200 and trace.json()["count"] == 2

        siem = client.get("/api/siem/events?action=TERMINATE_SESSION")
        assert siem.status_code == 200 and siem.json()["count"] == 1
        assert siem.json()["events"][0]["wazuh_rule_id"] == 100202

        # Write endpoints MUST return 403 Forbidden for analyst
        assert client.post("/api/firewall/block", json={"ip": "203.0.113.10"}).status_code == 403
        assert client.put("/api/policy", json={"defense_mode": "monitor"}).status_code == 403
        assert client.post("/api/firewall/whitelist/add", json={"ip": "100.64.0.1"}).status_code == 403

        # 2. Switch to Security Engineer (admin)
        client.post("/api/auth/logout")
        r_eng = client.post("/api/auth/login", json={"username": "admin", "password": "sentinel-admin"})
        assert r_eng.status_code == 200
        assert r_eng.json()["user"]["role"] == "engineer"

        # Block & unblock attacker IP
        r_blk = client.post("/api/firewall/block", json={"ip": "203.0.113.10"})
        assert r_blk.status_code == 200
        assert "203.0.113.10" in r_blk.json()["firewall"]["blocked_ips"]

        # Invalid IP & loopback removal must return 400
        assert client.post("/api/firewall/block", json={"ip": "not-an-ip"}).status_code == 400
        assert client.post("/api/firewall/whitelist/remove", json={"ip": "127.0.0.1"}).status_code == 400

        # Add & remove admin whitelist IP
        r_wl = client.post("/api/firewall/whitelist/add", json={"ip": "100.64.0.7"})
        assert r_wl.status_code == 200 and "100.64.0.7" in r_wl.json()["firewall"]["whitelist_ips"]
        r_unblk = client.post("/api/firewall/unblock", json={"ip": "203.0.113.10"})
        assert r_unblk.status_code == 200 and "203.0.113.10" not in r_unblk.json()["firewall"]["blocked_ips"]

        # Update live policy (writes config.yaml for daemon hot-reload)
        r_pol = client.put("/api/policy", json={
            "defense_mode": "monitor",
            "anomaly_threshold": 0.82,
            "min_streak_for_terminate": 4,
            "block_duration_minutes": 30,
        })
        assert r_pol.status_code == 200
        new_cfg = r_pol.json()["config"]
        assert new_cfg["system"]["defense_mode"] == "monitor"
        assert new_cfg["model"]["anomaly_threshold"] == 0.82
        assert new_cfg["reinforcement_learning"]["min_streak_for_terminate"] == 4
        assert new_cfg["firewall"]["block_duration_minutes"] == 30


def test_web_bounded_tail_reader_and_threshold_ordering():
    """Verifies memory-bounded tail reading, file-order session sorting, and threshold clamping."""
    from src.web.system_bridge import _read_tail_lines

    with tempfile.TemporaryDirectory() as tmpdir:
        big_log = os.path.join(tmpdir, "big.log")
        with open(big_log, "w", encoding="utf-8") as f:
            for i in range(2000):
                f.write(f"line_{i:04d}_" + ("x" * 60) + "\n")

        tail = _read_tail_lines(big_log, max_lines=5, max_bytes=4096)
        assert len(tail) == 5
        assert tail[-1].startswith("line_1999_")

        client = _make_test_client(tmpdir)
        client.post("/api/auth/login", json={"username": "admin", "password": "sentinel-admin"})
        # Attempt inverted thresholds (terminate < anomaly) -> must clamp terminate >= anomaly
        r = client.put("/api/policy", json={"anomaly_threshold": 0.85, "terminate_threshold": 0.60})
        assert r.status_code == 200
        cfg = r.json()["config"]
        assert cfg["reinforcement_learning"]["terminate_threshold"] >= cfg["model"]["anomaly_threshold"]


def test_web_manual_session_terminate_rbac_and_audit_log():
    """Verifies manual SIGKILL button enforces RBAC (403 analyst / 200 admin) and logs SIEM audit."""
    with tempfile.TemporaryDirectory() as tmpdir:
        client = _make_test_client(tmpdir)
        client.app.state.bridge.session_mgr.is_linux = False

        # Analyst cannot terminate sessions
        client.post("/api/auth/login", json={"username": "analyst", "password": "sentinel-analyst"})
        assert client.post("/api/sessions/sess_ardaozcan_4001/terminate", json={"user": "ardaozcan"}).status_code == 403

        # Engineer can terminate valid session and audit event is written to alerts.json
        client.post("/api/auth/logout")
        client.post("/api/auth/login", json={"username": "admin", "password": "sentinel-admin"})
        assert client.post("/api/sessions/invalid_id/terminate", json={"user": "ardaozcan"}).status_code == 400

        r = client.post(
            "/api/sessions/sess_ardaozcan_4001/terminate",
            json={"user": "ardaozcan", "src_ip": "10.0.2.2"},
        )
        assert r.status_code == 200
        assert r.json()["ok"] is True

        siem = client.get("/api/siem/events?limit=10").json()
        assert siem["events"][0]["defense_event"] == "manual_soc_mitigation"
        assert siem["events"][0]["extra"]["operator"] == "admin"


def test_web_overview_includes_live_policy_summary_and_favicon():
    """Verifies dynamic threshold payload in /api/overview and silent 204 /favicon.ico."""
    with tempfile.TemporaryDirectory() as tmpdir:
        client = _make_test_client(tmpdir)
        assert client.get("/favicon.ico").status_code == 204

        client.post("/api/auth/login", json={"username": "admin", "password": "sentinel-admin"})
        ov = client.get("/api/overview").json()
        assert ov["policy_summary"]["anomaly_threshold"] == 0.75
        assert ov["policy_summary"]["thinking_pause_ms"] == 2000
        assert "live_sessions" in ov["kpis"]


def test_web_live_proc_session_appears_at_zero_keystrokes(monkeypatch):
    """Verifies a brand-new SSH session discovered in /proc appears immediately at Row 1 with CANLI."""
    with tempfile.TemporaryDirectory() as tmpdir:
        client = _make_test_client(tmpdir)
        monkeypatch.setattr(
            client.app.state.bridge,
            "_discover_live_proc_sessions",
            lambda: [{"session_id": "sess_ardaozcan_9988", "user": "ardaozcan", "src_ip": "10.0.2.2", "pid": 9988}],
        )
        client.post("/api/auth/login", json={"username": "admin", "password": "sentinel-admin"})
        ov = client.get("/api/overview").json()
        assert ov["kpis"]["live_sessions"] == 1
        top = ov["sessions"][0]
        assert top["session_id"] == "sess_ardaozcan_9988"
        assert top["pid_alive"] is True
        assert top["action_taken"] == "BUFFERING"

        # Verify Linux TASK_COMM_LEN (15-char) truncated comm & full cmdline matching
        from src.web.system_bridge import SystemBridge
        assert SystemBridge._is_collector_process("keystroke_colle", "") is True
        assert SystemBridge._is_collector_process("bash", "/usr/local/libexec/insider-defense/keystroke_collector --silent") is True
        assert SystemBridge._is_collector_process("sshd", "/usr/sbin/sshd -D") is False



