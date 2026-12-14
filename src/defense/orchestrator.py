"""
Autonomous Cyber Defense Orchestrator Daemon
Runs 7/24 monitoring active multi-user SSH sessions.
Ensures:
- End-to-end inference and mitigation latency < 500ms
- CPU overhead <= 5% and RAM < 50MB via Zero-PyTorch Edge NumPy runtime
- Per-user behavioral biometric profiles (`checkpoints/profiles/<user>.npz`) with hot-reload
- Zero-downtime `config.yaml` hot-reload (defense_mode, thresholds, whitelist_ips, TTL)
- Safe unenrolled user grace policy (`unenrolled_policy: monitor`) so enrollment is never interrupted
- Real 5-stage physical enforcement: ALLOW / AUDIT_INCREASE (auditctl) / RATE_LIMIT (SIGUSR1 TTY tarpit) /
  TERMINATE_SESSION (surgical PID SIGKILL) / ISOLATE_IP (kernel-synced iptables DROP + TTL)
- Automatic stale session TTL eviction for flat long-term memory footprint
- Structured Wazuh SIEM logging (Rules 100200-100203, MITRE ATT&CK T1078)
"""

import time
import os
import yaml
import numpy as np
from typing import Dict, Any, Optional, Tuple

from src.feature_extraction.extractor import FeatureExtractor
from src.rl_agent.agent import DefenseAgent
from src.defense.firewall import FirewallManager
from src.defense.session_manager import SessionManager
from src.logging_siem.wazuh_logger import WazuhLogger
from src.sensor.collector_daemon import CollectorDaemon


class DefenseOrchestrator:
    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = config_path
        self._config_mtime: float = self._get_file_mtime(config_path)
        self._last_config_check: float = time.monotonic()
        self._last_eviction_check: float = time.monotonic()
        self.config = self._load_config(config_path)

        sys_cfg = self.config.get("system", {})
        sensor_cfg = self.config.get("sensor", {})
        fe_cfg = self.config.get("feature_extraction", {})
        rl_cfg = self.config.get("reinforcement_learning", {})
        model_cfg = self.config.get("model", {})

        self.defense_mode: str = str(sys_cfg.get("defense_mode", "autonomous")).lower()
        self.unenrolled_policy: str = str(sys_cfg.get("unenrolled_policy", "monitor")).lower()
        self.session_timeout_seconds: float = float(sensor_cfg.get("session_timeout_seconds", 300))
        self.anomaly_threshold: float = float(model_cfg.get("anomaly_threshold", 0.75))

        min_keys = int(sensor_cfg.get("min_keystrokes_for_inference", 8))
        self.extractor = FeatureExtractor(
            window_size=int(fe_cfg.get("window_size", 30)),
            min_keys=min_keys,
            thinking_pause_ms=float(fe_cfg.get("thinking_pause_ms", 2000.0)),
            thinking_pause_cap_ms=float(fe_cfg.get("thinking_pause_cap_ms", 1200.0)),
        )
        self.device = "cpu"

        self.base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        self.profiles_dir = os.path.join(self.base_dir, "checkpoints", "profiles")
        self.user_models: Dict[str, Tuple[float, Any]] = {}  # user -> (mtime, EdgeLSTMDetector)

        edge_npz = os.path.join(self.base_dir, "checkpoints", "edge_models.npz")
        agent_kwargs = dict(
            audit_threshold=float(rl_cfg.get("audit_threshold", 0.60)),
            rate_limit_threshold=float(rl_cfg.get("rate_limit_threshold", self.anomaly_threshold)),
            terminate_threshold=float(rl_cfg.get("terminate_threshold", 0.80)),
            isolate_threshold=float(rl_cfg.get("isolate_threshold", 0.88)),
            min_streak_for_terminate=int(rl_cfg.get("min_streak_for_terminate", 3)),
            min_streak_for_isolate=int(rl_cfg.get("min_streak_for_isolate", 4)),
        )

        if os.path.exists(edge_npz):
            # Ultra-lightweight Zero-PyTorch Edge Runtime (~20 MB RAM, fast boot under 5% CPUQuota)
            from src.models.edge_runtime import load_edge_models
            self.lstm, edge_ppo = load_edge_models(edge_npz)
            print(f"[+] Loaded Default Edge NumPy LSTM weights from {edge_npz} (zero-PyTorch runtime)")
            self.agent = DefenseAgent(preloaded_model=edge_ppo, **agent_kwargs)
        else:
            # Fallback to full PyTorch runtime
            from src.models.lstm_detector import KeystrokeLSTMDetector
            self.lstm = KeystrokeLSTMDetector()
            lstm_ckpt = model_cfg.get("lstm", {}).get("checkpoint_path")
            if lstm_ckpt and not os.path.isabs(lstm_ckpt):
                lstm_ckpt = os.path.join(self.base_dir, lstm_ckpt)

            if lstm_ckpt and os.path.exists(lstm_ckpt):
                try:
                    import torch
                    self.lstm.load_state_dict(torch.load(lstm_ckpt, map_location=self.device))
                    print(f"[+] Loaded LSTM weights from {lstm_ckpt}")
                except Exception as e:
                    print(f"[!] Warning: Could not load LSTM checkpoint: {e}")
            else:
                print(f"[!] Warning: LSTM checkpoint not found at {lstm_ckpt}")

            rl_ckpt = rl_cfg.get("checkpoint_path")
            if rl_ckpt and not os.path.isabs(rl_ckpt):
                rl_ckpt = os.path.join(self.base_dir, rl_ckpt)
            self.agent = DefenseAgent(checkpoint_path=rl_ckpt, **agent_kwargs)

        # Defense Actuators (with VPS admin whitelist, kernel iptables sync & automatic TTL unblock)
        fw_cfg = self.config.get("firewall", {})
        self.firewall = FirewallManager(
            backend=fw_cfg.get("backend", "iptables"),
            chain=fw_cfg.get("chain", fw_cfg.get("jail_chain", "INSIDER_DEFENSE")),
            whitelist_ips=fw_cfg.get("whitelist_ips", []),
            block_duration_minutes=fw_cfg.get("block_duration_minutes", 15.0),
        )
        self.session_mgr = SessionManager()

        # SIEM Logger
        self.logger = WazuhLogger(
            log_file=self.config.get("wazuh", {}).get("log_file", "logs/alerts.json"),
            socket_path=self.config.get("wazuh", {}).get("socket_path", "")
        )

        # Rolling Session Tracking
        self.session_ema_risk: Dict[str, float] = {}
        self.session_consec_anomalies: Dict[str, int] = {}
        self.session_users: Dict[str, str] = {}
        self.terminated_sessions = set()
        self.ip_offense_timestamps: Dict[str, list] = {}
        self.offense_window_seconds: float = 3600.0  # 1-hour sliding decay for repeat offenses

        # Preload existing per-user profiles
        self._discover_initial_profiles()

        # Warm up default model & RL agent to avoid cold-start latency spike
        try:
            dummy_seq = np.zeros((self.extractor.window_size, 4), dtype=np.float32)
            _ = self.lstm.predict_risk(dummy_seq, device=self.device)
            _ = self.agent.decide_action(np.zeros(4, dtype=np.float32))
            print("[+] Models warmed up (cold-start latency eliminated).")
        except Exception as e:
            print(f"[!] Model warmup skipped: {e}")

    @staticmethod
    def _get_file_mtime(path: str) -> float:
        try:
            return os.path.getmtime(path) if path and os.path.exists(path) else 0.0
        except OSError:
            return 0.0

    def _apply_config(self, cfg: Dict[str, Any]):
        """Applies updated configuration parameters live without restarting the daemon."""
        self.config = cfg
        sys_cfg = cfg.get("system", {})
        sensor_cfg = cfg.get("sensor", {})
        fe_cfg = cfg.get("feature_extraction", {})
        rl_cfg = cfg.get("reinforcement_learning", {})
        model_cfg = cfg.get("model", {})
        fw_cfg = cfg.get("firewall", {})

        self.defense_mode = str(sys_cfg.get("defense_mode", self.defense_mode)).lower()
        self.unenrolled_policy = str(sys_cfg.get("unenrolled_policy", self.unenrolled_policy)).lower()
        self.session_timeout_seconds = float(sensor_cfg.get("session_timeout_seconds", self.session_timeout_seconds))
        self.anomaly_threshold = float(model_cfg.get("anomaly_threshold", self.anomaly_threshold))

        self.extractor.update_params(
            min_keys=int(sensor_cfg.get("min_keystrokes_for_inference", self.extractor.min_keys)),
            thinking_pause_ms=float(fe_cfg.get("thinking_pause_ms", self.extractor.thinking_pause_ms)),
            thinking_pause_cap_ms=float(fe_cfg.get("thinking_pause_cap_ms", self.extractor.thinking_pause_cap_ms)),
        )
        self.agent.update_thresholds(
            audit_threshold=float(rl_cfg.get("audit_threshold", self.agent.audit_threshold)),
            rate_limit_threshold=float(rl_cfg.get("rate_limit_threshold", self.anomaly_threshold)),
            terminate_threshold=float(rl_cfg.get("terminate_threshold", self.agent.terminate_threshold)),
            isolate_threshold=float(rl_cfg.get("isolate_threshold", self.agent.isolate_threshold)),
            min_streak_for_terminate=int(rl_cfg.get("min_streak_for_terminate", self.agent.min_streak_for_terminate)),
            min_streak_for_isolate=int(rl_cfg.get("min_streak_for_isolate", self.agent.min_streak_for_isolate)),
        )
        self.firewall.update_policy(
            whitelist_ips=fw_cfg.get("whitelist_ips", None),
            block_duration_minutes=fw_cfg.get("block_duration_minutes", None),
        )

    def _maybe_reload_config(self, force: bool = False):
        """Checks config.yaml mtime (at most every 2s) and hot-reloads policy changes."""
        now = time.monotonic()
        if not force and (now - self._last_config_check) < 2.0:
            return
        self._last_config_check = now
        mtime = self._get_file_mtime(self.config_path)
        if mtime > 0.0 and mtime != self._config_mtime:
            try:
                new_cfg = self._load_config(self.config_path)
                self._apply_config(new_cfg)
                self._config_mtime = mtime
                print(
                    f"[+] Hot-reloaded config.yaml -> mode={self.defense_mode}, "
                    f"unenrolled={self.unenrolled_policy}, threshold={self.anomaly_threshold:.2f}, "
                    f"streak>={self.agent.min_streak_for_terminate}"
                )
            except Exception as e:
                print(f"[!] Config hot-reload failed (keeping previous policy): {e}")

    def evict_stale_sessions(self, now: Optional[float] = None) -> int:
        """Evicts idle session states exceeding session_timeout_seconds to keep RAM flat."""
        expired_ids = self.extractor.evict_expired(self.session_timeout_seconds, now=now)
        for sid in expired_ids:
            self.session_ema_risk.pop(sid, None)
            self.session_consec_anomalies.pop(sid, None)
            uname = self.session_users.pop(sid, None)
            self.session_mgr.rate_limited_sessions.discard(sid)
            if uname and uname not in self.session_users.values():
                self.session_mgr.clear_audit(uname)
        # Prevent unbounded growth of terminated_sessions set over months of uptime
        if len(self.terminated_sessions) > 2048:
            self.terminated_sessions.clear()
        return len(expired_ids)

    def _maybe_evict_stale_sessions(self):
        now = time.monotonic()
        if (now - self._last_eviction_check) >= 60.0:
            self._last_eviction_check = now
            evicted = self.evict_stale_sessions(now=now)
            if evicted > 0:
                print(f"[*] Evicted {evicted} expired idle SSH session(s) from memory.")

    def _discover_initial_profiles(self):
        if not os.path.isdir(self.profiles_dir):
            return
        for fname in sorted(os.listdir(self.profiles_dir)):
            if fname.endswith(".npz"):
                username = fname[:-4]
                self._get_model_for_user(username)

    def _get_model_for_user(self, username: str):
        """
        Returns (model, profile_label) for a given Linux username.
        Hot-reloads `checkpoints/profiles/<username>.npz` automatically when enrolled or updated.
        Falls back cleanly to default model if user has no personal profile yet.
        """
        safe_user = "".join(c for c in (username or "") if c.isalnum() or c in ("_", "-", "."))
        profile_path = os.path.join(self.profiles_dir, f"{safe_user}.npz")

        if safe_user and os.path.exists(profile_path):
            try:
                mtime = os.path.getmtime(profile_path)
                cached = self.user_models.get(safe_user)
                if cached is not None and cached[0] == mtime:
                    return cached[1], f"profile:{safe_user}"
                from src.models.edge_runtime import load_edge_models
                user_lstm, _ = load_edge_models(profile_path)
                self.user_models[safe_user] = (mtime, user_lstm)
                print(f"[+] Loaded/Hot-reloaded personal profile for user '{safe_user}' ({profile_path})")
                return user_lstm, f"profile:{safe_user}"
            except Exception as e:
                print(f"[!] Could not load profile for '{safe_user}': {e}; using default model.")

        return self.lstm, "default"

    def _record_ip_offense(self, src_ip: str, now: Optional[float] = None) -> int:
        """Records an IP offense in a 60-minute sliding window and returns active count."""
        current = time.monotonic() if now is None else now
        cutoff = current - self.offense_window_seconds
        recent = [t for t in self.ip_offense_timestamps.get(src_ip, []) if t >= cutoff]
        recent.append(current)
        self.ip_offense_timestamps[src_ip] = recent
        return len(recent)

    def _load_config(self, path: str) -> Dict[str, Any]:
        if path and os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
        return {}

    def process_keystroke_event(self, event: dict) -> dict:
        """
        Processes a single keystroke event through the pipeline:
        Hot-Reload -> Per-User Profile -> Features -> Edge LSTM -> PPO -> Real OS Enforcement -> Wazuh SIEM
        """
        start_time = time.perf_counter()

        self._maybe_reload_config()
        self._maybe_evict_stale_sessions()

        session_id = event.get("session_id", "unknown_session")
        user = event.get("user", "unknown_user")
        src_ip = event.get("src_ip", "127.0.0.1")
        is_root = bool(event.get("is_root", user == "root"))

        # Drop any queued packets belonging to an already-terminated session
        if session_id in self.terminated_sessions:
            return {"status": "terminated_ignored", "session_id": session_id}

        self.session_users[session_id] = user

        # 1. Feature Extraction
        feature_matrix = self.extractor.process_event(event)
        buf = self.extractor.sessions.get(session_id)
        count = len(buf.flight_times) if buf else 0

        if feature_matrix is None:
            print(f"[*] Keystroke received ({count}/{self.extractor.min_keys} min) for {user} (flight: {event.get('flight_time_ms', 0):.1f}ms)...")
            return {"status": "buffering", "session_id": session_id}

        # 2. Per-User LSTM Anomaly Detection (Latency ~ 2-5ms)
        active_lstm, profile_label = self._get_model_for_user(user)
        risk_score = active_lstm.predict_risk(feature_matrix, device=self.device)

        # Update EMA risk and anomaly streak
        prev_ema = self.session_ema_risk.get(session_id, risk_score)
        ema_risk = 0.8 * prev_ema + 0.2 * risk_score
        self.session_ema_risk[session_id] = ema_risk

        streak = self.session_consec_anomalies.get(session_id, 0)
        streak = (streak + 1) if risk_score >= self.anomaly_threshold else max(0, streak - 1)
        self.session_consec_anomalies[session_id] = streak

        # 3. Real RL Context Score (session maturity + root privilege elevation) & PPO Decision (< 0.2ms)
        context_score = min(1.0, 0.25 + 0.55 * min(count / 40.0, 1.0) + (0.20 if is_root else 0.0))
        observation = np.array([risk_score, ema_risk, min(streak / 5.0, 1.0), context_score], dtype=np.float32)
        action_id, action_name = self.agent.decide_action(observation)

        # Determine whether physical OS enforcement is permitted for this session
        unenrolled_monitor = (profile_label == "default" and self.unenrolled_policy == "monitor")
        enforcement_allowed = (self.defense_mode == "autonomous") and not unenrolled_monitor
        enforced = False

        # 4. Real 5-Stage Autonomous OS Enforcement
        firewall_blocked = False
        if enforcement_allowed:
            if action_name == "ALLOW":
                # Restore full typing speed if session recovered from RATE_LIMIT
                self.session_mgr.clear_rate_limit(session_id)
                enforced = True
            elif action_name == "AUDIT_INCREASE":
                enforced = self.session_mgr.increase_audit(user, session_id, background=True)
            elif action_name == "RATE_LIMIT":
                self.session_mgr.increase_audit(user, session_id, background=True)
                enforced = self.session_mgr.apply_rate_limit(session_id)
            elif action_name == "TERMINATE_SESSION":
                offenses = self._record_ip_offense(src_ip)
                self.session_mgr.terminate_session(session_id, username=user)
                self.session_mgr.clear_audit(user, background=True)
                if offenses >= 2:
                    action_id, action_name = 4, "ISOLATE_IP"
                    firewall_blocked = self.firewall.block_ip(src_ip)
                self.terminated_sessions.add(session_id)
                self.extractor.clear_session(session_id)
                self.session_users.pop(session_id, None)
                enforced = True
            elif action_name == "ISOLATE_IP":
                self._record_ip_offense(src_ip)
                self.session_mgr.terminate_session(session_id, username=user)
                self.session_mgr.clear_audit(user, background=True)
                firewall_blocked = self.firewall.block_ip(src_ip)
                self.terminated_sessions.add(session_id)
                self.extractor.clear_session(session_id)
                self.session_users.pop(session_id, None)
                enforced = True
        else:
            # Monitor-only mode (or unenrolled user safely completing `enroll`)
            if unenrolled_monitor and action_name != "ALLOW":
                print(f"[*] [MONITOR-ONLY: unenrolled user '{user}'] Risk={risk_score:.3f} (recommended {action_name}, not enforced until enrolled)")

        latency_ms = (time.perf_counter() - start_time) * 1000.0

        mode_tag = "AUTONOMOUS" if enforcement_allowed else ("MONITOR-UNENROLLED" if unenrolled_monitor else self.defense_mode.upper())
        print(
            f"[!] [ANALYSIS #{count}] [{mode_tag}] user={user} ({profile_label}) | "
            f"Risk: {risk_score:.3f} | EMA: {ema_risk:.3f} | Streak: {streak} | "
            f"Action: {action_name} | Latency: {latency_ms:.2f}ms"
        )

        # 5. Wazuh SIEM Security Event (matches rules 100200-100203)
        # In monitor / monitor-unenrolled mode, never emit fake TERMINATE/ISOLATE_IP enforcement
        # into Wazuh 100202/100203; log MONITOR_ONLY + recommended_action instead!
        logged_action = action_name if enforcement_allowed else ("MONITOR_ONLY" if action_name != "ALLOW" else "ALLOW")
        event_type = "anomaly_detected" if logged_action != "ALLOW" else "keystroke_analysis"
        self.logger.log_event(
            event_type=event_type,
            user=user,
            session_id=session_id,
            src_ip=src_ip,
            risk_score=risk_score,
            action_taken=logged_action,
            latency_ms=latency_ms,
            extra={
                "action_id": action_id,
                "recommended_action": action_name,
                "streak": streak,
                "ema_risk": round(ema_risk, 4),
                "context_score": round(context_score, 3),
                "profile": profile_label,
                "defense_mode": mode_tag.lower(),
                "enforced": enforced,
                "firewall_blocked": firewall_blocked,
                "flight_time_ms": round(float(event.get("flight_time_ms", 0.0)), 2),
            }
        )

        return {
            "session_id": session_id,
            "user": user,
            "profile": profile_label,
            "risk_score": risk_score,
            "context_score": context_score,
            "action": action_name,
            "enforced": enforced,
            "defense_mode": mode_tag.lower(),
            "latency_ms": latency_ms,
        }

    def start_daemon(self):
        sock_path = self.config.get("sensor", {}).get("socket_path", "/var/run/insider_sensor.sock")
        collector = CollectorDaemon(socket_path=sock_path)
        print(
            f"[*] Autonomous Defense Daemon running (mode={self.defense_mode}, "
            f"unenrolled={self.unenrolled_policy}, Multi-User Profiles: {len(self.user_models)} loaded)."
        )
        print(f"[*] Listening for keystroke sensor telemetry on {sock_path}...")
        print("[*] Press Ctrl+C to terminate.")
        try:
            collector.listen(callback=self.process_keystroke_event)
        except KeyboardInterrupt:
            print("\n[*] Stopping defense daemon.")
            collector.close()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Autonomous Cyber Defense Orchestrator Daemon")
    parser.add_argument("--config", default="config/config.yaml", help="Path to configuration YAML")
    args = parser.parse_args()

    orchestrator = DefenseOrchestrator(config_path=args.config)
    orchestrator.start_daemon()
