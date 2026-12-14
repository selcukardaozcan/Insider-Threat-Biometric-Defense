"""
Live System Bridge for SENTINEL-AI SOC Web Console.
Connects FastAPI endpoints directly to real Linux runtime state:
  - systemd service health (RAM MB, CPUQuota, PID, socket, auditd, wazuh-manager)
  - /var/log/insider_defense/alerts.json (with local logs/alerts.json fallback)
  - /var/ossec/logs/alerts/alerts.json (live Wazuh 100200-100203 rule alerts)
  - checkpoints/profiles/*.npz & data/enrollment_*.json (multi-user profiles)
  - FirewallManager (live iptables INSIDER_DEFENSE list/block/unblock/flush)
  - config/config.yaml (live read/write -> hot-reloaded by daemon in <= 2s)
"""

import ipaddress
import json
import os
import platform
import subprocess
import time
from collections import Counter, defaultdict
from datetime import datetime
from typing import Any, Dict, List, Optional

import yaml

from src.defense.firewall import FirewallManager
from src.defense.session_manager import SessionManager
from src.logging_siem.wazuh_logger import WazuhLogger


WAZUH_RULE_MAP = {
    "ALLOW": {"rule_id": 100200, "level": 3, "label": "Normal Biyometri", "mitre": []},
    "MONITOR_ONLY": {"rule_id": 100201, "level": 8, "label": "İzleme Modu Anomalisi (Müdahale Yok)", "mitre": ["T1078"]},
    "AUDIT_INCREASE": {"rule_id": 100201, "level": 8, "label": "Biyometrik Anomali (Denetim Artırıldı)", "mitre": ["T1078"]},
    "RATE_LIMIT": {"rule_id": 100201, "level": 8, "label": "Yüksek Anomali (TTY Tarpit Aktif)", "mitre": ["T1078"]},
    "TERMINATE_SESSION": {"rule_id": 100202, "level": 12, "label": "İç Tehdit Doğrulandı (SIGKILL)", "mitre": ["T1078.003"]},
    "ISOLATE_IP": {"rule_id": 100203, "level": 14, "label": "Kritik İç Tehdit (IP Karantina)", "mitre": ["T1078", "T1021.004"]},
}


def _capture(cmd: List[str], timeout: float = 2.5) -> str:
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
        return res.stdout.strip()
    except Exception:
        return ""


def _validate_ip(raw_ip: str) -> str:
    ip_str = (raw_ip or "").strip()
    if not ip_str:
        raise ValueError("IP adresi boş olamaz.")
    # Raises ValueError if invalid IPv4/IPv6
    ipaddress.ip_address(ip_str)
    return ip_str


def _read_tail_lines(path: str, max_lines: int = 500, max_bytes: int = 512 * 1024) -> List[str]:
    """
    Memory-bounded tail reader using EOF seek().
    Keeps RAM < 1 MB even if alerts.json or Wazuh logs grow to gigabytes.
    """
    if not path or not os.path.exists(path):
        return []
    try:
        size = os.path.getsize(path)
        with open(path, "rb") as f:
            if size > max_bytes:
                f.seek(size - max_bytes)
                raw = f.read()
                # Drop partial first line after mid-file seek
                nl = raw.find(b"\n")
                if nl != -1:
                    raw = raw[nl + 1:]
            else:
                raw = f.read()
        lines = raw.decode("utf-8", errors="ignore").splitlines()
        return lines[-max_lines:]
    except OSError:
        return []


class SystemBridge:
    def __init__(self, base_dir: Optional[str] = None, config_path: Optional[str] = None, alerts_file: Optional[str] = None):
        self.base_dir = base_dir or os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        self.config_path = config_path or os.path.join(self.base_dir, "config", "config.yaml")
        self.profiles_dir = os.path.join(self.base_dir, "checkpoints", "profiles")
        self.data_dir = os.path.join(self.base_dir, "data")
        self.wazuh_alerts_path = "/var/ossec/logs/alerts/alerts.json"
        self._explicit_alerts_file = alerts_file

        cfg = self.get_config()
        fw_cfg = cfg.get("firewall", {})
        self.firewall = FirewallManager(
            backend=fw_cfg.get("backend", "iptables"),
            chain=fw_cfg.get("chain", "INSIDER_DEFENSE"),
            whitelist_ips=fw_cfg.get("whitelist_ips", []),
            block_duration_minutes=fw_cfg.get("block_duration_minutes", 15.0),
        )
        self.session_mgr = SessionManager()
        self.logger = WazuhLogger(
            log_file=self.resolve_alerts_file(),
            socket_path=cfg.get("wazuh", {}).get("socket_path", ""),
        )

    @staticmethod
    def _is_pid_alive(session_id: str) -> Optional[bool]:
        pid = SessionManager.extract_pid(session_id)
        if pid is None or platform.system().lower() != "linux":
            return None
        stat_path = f"/proc/{pid}/stat"
        if not os.path.exists(stat_path):
            return False
        try:
            with open(stat_path, "r", encoding="utf-8", errors="ignore") as f:
                raw = f.read()
            # Format: "<pid> (<comm>) <state> ..." -> state 'Z' (zombie) or 'X' (dead) means terminated
            rparen = raw.rfind(")")
            if rparen != -1 and len(raw) > rparen + 2:
                proc_state = raw[rparen + 2]
                if proc_state in ("Z", "X", "x"):
                    return False
        except OSError:
            return False
        return True

    @staticmethod
    def _is_collector_process(comm: str, cmdline: str) -> bool:
        """
        Matches keystroke_collector safely even though Linux TASK_COMM_LEN truncates
        /proc/<pid>/comm to 15 chars ('keystroke_colle').
        """
        if "keystroke_collector" in (cmdline or ""):
            return True
        return (comm or "").startswith("keystroke_colle")

    @staticmethod
    def _discover_live_proc_sessions() -> List[Dict[str, Any]]:
        """
        Scans Linux /proc for active `keystroke_collector` SSH sensor processes so newly
        opened SSH sessions appear IMMEDIATELY in the SOC dashboard (even before 8 keystrokes!).
        """
        if platform.system().lower() != "linux" or not os.path.isdir("/proc"):
            return []
        live = []
        try:
            import pwd
        except ImportError:
            return []
        for entry in os.listdir("/proc"):
            if not entry.isdigit():
                continue
            pid = int(entry)
            try:
                comm = ""
                cmdline = ""
                try:
                    with open(f"/proc/{pid}/comm", "r", encoding="utf-8", errors="ignore") as f:
                        comm = f.read().strip()
                except OSError:
                    pass
                try:
                    with open(f"/proc/{pid}/cmdline", "rb") as cf:
                        cmdline = cf.read().replace(b"\x00", b" ").decode("utf-8", errors="ignore").strip()
                except OSError:
                    pass
                if not SystemBridge._is_collector_process(comm, cmdline):
                    continue
                # Skip zombie processes
                if SystemBridge._is_pid_alive(f"sess_x_{pid}") is False:
                    continue
                st = os.stat(f"/proc/{pid}")
                try:
                    uname = pwd.getpwuid(st.st_uid).pw_name
                except KeyError:
                    uname = str(st.st_uid)
                src_ip = "-"
                try:
                    with open(f"/proc/{pid}/environ", "rb") as ef:
                        for kv in ef.read().split(b"\x00"):
                            if kv.startswith(b"SSH_CLIENT="):
                                val = kv.split(b"=", 1)[1].decode("utf-8", errors="ignore").strip()
                                if val:
                                    src_ip = val.split()[0]
                                break
                except OSError:
                    pass
                live.append({
                    "session_id": f"sess_{uname}_{pid}",
                    "user": uname,
                    "src_ip": src_ip,
                    "pid": pid,
                })
            except OSError:
                continue
        return live

    def terminate_session_manual(self, session_id: str, username: str = "", src_ip: str = "-", actor: str = "admin") -> Dict[str, Any]:
        """Executes real surgical PID SIGKILL from SOC Web Console and logs SIEM audit record."""
        if not session_id or not session_id.startswith("sess_"):
            raise ValueError("Geçersiz oturum ID formatı.")
        t0 = time.perf_counter()
        ok = self.session_mgr.terminate_session(session_id, username=username or None)
        latency_ms = (time.perf_counter() - t0) * 1000.0
        self.logger.log_event(
            event_type="manual_soc_mitigation",
            user=username or "unknown",
            session_id=session_id,
            src_ip=src_ip or "-",
            risk_score=1.0,
            action_taken="TERMINATE_SESSION",
            latency_ms=latency_ms,
            extra={
                "source": "soc_web_console",
                "operator": actor,
                "enforced": ok,
                "defense_mode": "manual_soc",
            },
        )
        return {"ok": ok, "session_id": session_id, "latency_ms": round(latency_ms, 2)}

    def resolve_alerts_file(self) -> str:
        if self._explicit_alerts_file:
            return self._explicit_alerts_file
        cfg = self.get_config()
        primary = cfg.get("wazuh", {}).get("log_file", "/var/log/insider_defense/alerts.json")
        if os.path.exists(primary):
            return primary
        fallback = os.path.join(self.base_dir, "logs", "alerts.json")
        if os.path.exists(fallback):
            return fallback
        return primary

    def get_config(self) -> Dict[str, Any]:
        if os.path.exists(self.config_path):
            with open(self.config_path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
        return {}

    def save_config(self, updates: Dict[str, Any]) -> Dict[str, Any]:
        cfg = self.get_config()
        sys_cfg = cfg.setdefault("system", {})
        sensor_cfg = cfg.setdefault("sensor", {})
        fe_cfg = cfg.setdefault("feature_extraction", {})
        model_cfg = cfg.setdefault("model", {})
        rl_cfg = cfg.setdefault("reinforcement_learning", {})
        fw_cfg = cfg.setdefault("firewall", {})

        if "defense_mode" in updates and updates["defense_mode"] in ("autonomous", "monitor", "simulation"):
            sys_cfg["defense_mode"] = updates["defense_mode"]
        if "unenrolled_policy" in updates and updates["unenrolled_policy"] in ("monitor", "default_model"):
            sys_cfg["unenrolled_policy"] = updates["unenrolled_policy"]
        if "min_keystrokes_for_inference" in updates:
            sensor_cfg["min_keystrokes_for_inference"] = max(4, min(30, int(updates["min_keystrokes_for_inference"])))
        if "session_timeout_seconds" in updates:
            sensor_cfg["session_timeout_seconds"] = max(30, min(86400, int(updates["session_timeout_seconds"])))
        if "thinking_pause_ms" in updates:
            fe_cfg["thinking_pause_ms"] = max(500, min(15000, int(updates["thinking_pause_ms"])))
        if "thinking_pause_cap_ms" in updates:
            fe_cfg["thinking_pause_cap_ms"] = max(300, min(5000, int(updates["thinking_pause_cap_ms"])))
        if "anomaly_threshold" in updates:
            val = max(0.30, min(0.98, float(updates["anomaly_threshold"])))
            model_cfg["anomaly_threshold"] = round(val, 2)
            rl_cfg["rate_limit_threshold"] = round(val, 2)
        if "audit_threshold" in updates:
            rl_cfg["audit_threshold"] = round(max(0.20, min(0.95, float(updates["audit_threshold"]))), 2)
        if "terminate_threshold" in updates:
            rl_cfg["terminate_threshold"] = round(max(0.50, min(0.99, float(updates["terminate_threshold"]))), 2)
        # Enforce threshold ordering invariant: terminate_threshold >= anomaly_threshold
        cur_anom = float(model_cfg.get("anomaly_threshold", 0.75))
        cur_term = float(rl_cfg.get("terminate_threshold", 0.80))
        if cur_term < cur_anom:
            rl_cfg["terminate_threshold"] = round(min(0.99, cur_anom), 2)
        if "isolate_threshold" in updates:
            rl_cfg["isolate_threshold"] = round(max(0.60, min(0.99, float(updates["isolate_threshold"]))), 2)
        if "min_streak_for_terminate" in updates:
            ms = max(2, min(10, int(updates["min_streak_for_terminate"])))
            rl_cfg["min_streak_for_terminate"] = ms
            rl_cfg["min_streak_for_isolate"] = max(ms + 1, int(rl_cfg.get("min_streak_for_isolate", ms + 1)))
        if "block_duration_minutes" in updates:
            fw_cfg["block_duration_minutes"] = max(1, min(1440, int(updates["block_duration_minutes"])))

        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        with open(self.config_path, "w", encoding="utf-8") as f:
            yaml.safe_dump(cfg, f, sort_keys=False, allow_unicode=True)

        self.firewall.update_policy(
            whitelist_ips=fw_cfg.get("whitelist_ips", []),
            block_duration_minutes=fw_cfg.get("block_duration_minutes", 15.0),
        )
        return cfg

    def get_service_health(self) -> Dict[str, Any]:
        is_linux = platform.system().lower() == "linux"
        cfg = self.get_config()
        sock_path = cfg.get("sensor", {}).get("socket_path", "/var/run/insider_sensor.sock")

        if not is_linux:
            return {
                "platform": platform.system(),
                "is_linux": False,
                "service_active": False,
                "service_state": "dev-local",
                "main_pid": None,
                "ram_mb": 0.0,
                "cpu_quota": "5% (50ms)",
                "socket_active": False,
                "socket_path": sock_path,
                "auditd_state": "non-linux",
                "wazuh_state": "non-linux",
                "defense_mode": cfg.get("system", {}).get("defense_mode", "autonomous"),
                "unenrolled_policy": cfg.get("system", {}).get("unenrolled_policy", "monitor"),
            }

        state = _capture(["systemctl", "is-active", "insider-defense.service"]) or "inactive"
        props = _capture([
            "systemctl", "show", "insider-defense.service",
            "-p", "MainPID", "-p", "MemoryCurrent", "-p", "CPUQuotaPerSecUSec"
        ])
        kv = dict(line.split("=", 1) for line in props.splitlines() if "=" in line)
        mem_raw = kv.get("MemoryCurrent", "0")
        ram_mb = round(int(mem_raw) / (1024 * 1024), 1) if mem_raw.isdigit() else 0.0
        pid = int(kv["MainPID"]) if kv.get("MainPID", "").isdigit() and int(kv["MainPID"]) > 0 else None

        return {
            "platform": "Linux",
            "is_linux": True,
            "service_active": state == "active",
            "service_state": state,
            "main_pid": pid,
            "ram_mb": ram_mb,
            "cpu_quota": kv.get("CPUQuotaPerSecUSec", "50ms") + " (%5)",
            "socket_active": os.path.exists(sock_path),
            "socket_path": sock_path,
            "auditd_state": _capture(["systemctl", "is-active", "auditd"]) or "inactive",
            "wazuh_state": _capture(["systemctl", "is-active", "wazuh-manager"]) or "not-installed",
            "defense_mode": cfg.get("system", {}).get("defense_mode", "autonomous"),
            "unenrolled_policy": cfg.get("system", {}).get("unenrolled_policy", "monitor"),
        }

    def read_events(self, limit: int = 300) -> List[Dict[str, Any]]:
        path = self.resolve_alerts_file()
        lines = _read_tail_lines(path, max_lines=limit)
        events = []
        for ln in lines:
            ln = ln.strip()
            if not ln:
                continue
            try:
                ev = json.loads(ln)
                action = ev.get("action_taken", "ALLOW")
                meta = WAZUH_RULE_MAP.get(action, WAZUH_RULE_MAP["ALLOW"])
                ev["wazuh_rule_id"] = meta["rule_id"]
                ev["wazuh_level"] = meta["level"]
                ev["wazuh_label"] = meta["label"]
                ev["mitre_ids"] = meta["mitre"]
                events.append(ev)
            except json.JSONDecodeError:
                continue
        return events

    def read_wazuh_native_alerts(self, limit: int = 40) -> List[Dict[str, Any]]:
        """Reads genuine Wazuh Manager triggered alerts matching our 100200-100203 rules if present."""
        lines = _read_tail_lines(self.wazuh_alerts_path, max_lines=500, max_bytes=1024 * 1024)
        matched = []
        for ln in reversed(lines):
            if '"10020' not in ln and "insider_defense" not in ln:
                continue
            try:
                rec = json.loads(ln)
                rid = str(rec.get("rule", {}).get("id", ""))
                if rid.startswith("10020"):
                    matched.append({
                        "timestamp": rec.get("timestamp", ""),
                        "rule_id": rid,
                        "level": rec.get("rule", {}).get("level", 0),
                        "description": rec.get("rule", {}).get("description", ""),
                        "mitre": rec.get("rule", {}).get("mitre", {}).get("id", []),
                        "data": rec.get("data", {}),
                    })
                    if len(matched) >= limit:
                        break
            except json.JSONDecodeError:
                continue
        return matched

    def get_profiles(self) -> List[Dict[str, Any]]:
        profiles = []
        if os.path.isdir(self.profiles_dir):
            for fname in sorted(os.listdir(self.profiles_dir)):
                if not fname.endswith(".npz"):
                    continue
                uname = fname[:-4]
                fpath = os.path.join(self.profiles_dir, fname)
                st = os.stat(fpath)
                enroll_json = os.path.join(self.data_dir, f"enrollment_{uname}.json")
                key_count = None
                mean_ms = None
                if os.path.exists(enroll_json):
                    try:
                        with open(enroll_json, "r", encoding="utf-8") as f:
                            fl = [v for v in json.load(f).get("flights_ms", []) if 20.0 <= v <= 1800.0]
                        if fl:
                            key_count = len(fl)
                            mean_ms = round(sum(fl) / len(fl), 1)
                    except Exception:
                        pass
                profiles.append({
                    "username": uname,
                    "filename": fname,
                    "size_kb": round(st.st_size / 1024.0, 1),
                    "updated_at": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M"),
                    "key_count": key_count,
                    "mean_flight_ms": mean_ms,
                })
        return profiles

    def get_firewall_state(self) -> Dict[str, Any]:
        cfg = self.get_config()
        fw_cfg = cfg.get("firewall", {})
        blocked = self.firewall.list_blocked_ips()
        whitelist = [str(x) for x in fw_cfg.get("whitelist_ips", ["127.0.0.1", "::1"])]
        return {
            "backend": fw_cfg.get("backend", "iptables"),
            "chain": fw_cfg.get("chain", "INSIDER_DEFENSE"),
            "block_duration_minutes": fw_cfg.get("block_duration_minutes", 15),
            "blocked_ips": blocked,
            "whitelist_ips": whitelist,
        }

    def block_ip(self, ip: str) -> Dict[str, Any]:
        valid = _validate_ip(ip)
        ok = self.firewall.block_ip(valid)
        if not ok:
            raise ValueError(f"{valid} beyaz listede veya bloklanamadı.")
        return self.get_firewall_state()

    def unblock_ip(self, ip: str) -> Dict[str, Any]:
        valid = _validate_ip(ip)
        self.firewall.unblock_ip(valid)
        return self.get_firewall_state()

    def unblock_all(self) -> Dict[str, Any]:
        self.firewall.unblock_all()
        return self.get_firewall_state()

    def add_whitelist_ip(self, ip: str) -> Dict[str, Any]:
        valid = _validate_ip(ip)
        cfg = self.get_config()
        fw = cfg.setdefault("firewall", {})
        wl = fw.setdefault("whitelist_ips", ["127.0.0.1", "::1"])
        if valid not in wl:
            wl.append(valid)
            with open(self.config_path, "w", encoding="utf-8") as f:
                yaml.safe_dump(cfg, f, sort_keys=False, allow_unicode=True)
            self.firewall.update_policy(whitelist_ips=wl)
        return self.get_firewall_state()

    def remove_whitelist_ip(self, ip: str) -> Dict[str, Any]:
        valid = _validate_ip(ip)
        if valid in ("127.0.0.1", "::1"):
            raise ValueError("Loopback adresleri (127.0.0.1 / ::1) beyaz listeden kaldırılamaz.")
        cfg = self.get_config()
        fw = cfg.setdefault("firewall", {})
        wl = [x for x in fw.get("whitelist_ips", ["127.0.0.1", "::1"]) if str(x) != valid]
        fw["whitelist_ips"] = wl
        with open(self.config_path, "w", encoding="utf-8") as f:
            yaml.safe_dump(cfg, f, sort_keys=False, allow_unicode=True)
        self.firewall.update_policy(whitelist_ips=wl)
        return self.get_firewall_state()

    def get_overview(self) -> Dict[str, Any]:
        events = self.read_events(limit=500)
        health = self.get_service_health()
        fw = self.get_firewall_state()
        profiles = self.get_profiles()

        # Aggregate per-session live view
        sessions_map: Dict[str, Dict[str, Any]] = {}
        latencies: List[float] = []
        action_counts = Counter()
        hourly_counts = defaultdict(lambda: {"allow": 0, "warn": 0, "critical": 0})

        for order_idx, ev in enumerate(events):
            act = ev.get("action_taken", "ALLOW")
            action_counts[act] += 1
            lat = ev.get("latency_ms")
            if isinstance(lat, (int, float)):
                latencies.append(float(lat))

            ts = str(ev.get("timestamp", ""))
            hour_bucket = ts[11:13] + ":00" if len(ts) >= 13 else "--:--"
            if act == "ALLOW":
                hourly_counts[hour_bucket]["allow"] += 1
            elif act in ("AUDIT_INCREASE", "RATE_LIMIT"):
                hourly_counts[hour_bucket]["warn"] += 1
            else:
                hourly_counts[hour_bucket]["critical"] += 1

            sid = ev.get("session_id", "unknown")
            extra = ev.get("extra", {}) or {}
            sessions_map[sid] = {
                "session_id": sid,
                "user": ev.get("user", "unknown"),
                "src_ip": ev.get("src_ip", "-"),
                "profile": extra.get("profile", "default"),
                "risk_score": ev.get("risk_score", 0.0),
                "ema_risk": extra.get("ema_risk", ev.get("risk_score", 0.0)),
                "streak": extra.get("streak", 0),
                "flight_time_ms": extra.get("flight_time_ms"),
                "action_taken": act,
                "defense_mode": extra.get("defense_mode", "autonomous"),
                "latency_ms": ev.get("latency_ms", 0.0),
                "last_seen": ts,
                "_order": order_idx,
            }

        # Merge real-time /proc keystroke_collector sessions (visible immediately even before min_keys=8!)
        live_proc = self._discover_live_proc_sessions()
        max_order = len(events) + 100
        for idx, lp in enumerate(live_proc):
            sid = lp["session_id"]
            if sid not in sessions_map:
                prof_exists = os.path.exists(os.path.join(self.profiles_dir, f"{lp['user']}.npz"))
                sessions_map[sid] = {
                    "session_id": sid,
                    "user": lp["user"],
                    "src_ip": lp["src_ip"],
                    "profile": f"profile:{lp['user']}" if prof_exists else "default",
                    "risk_score": 0.0,
                    "ema_risk": 0.0,
                    "streak": 0,
                    "flight_time_ms": None,
                    "action_taken": "BUFFERING",
                    "defense_mode": health.get("defense_mode", "autonomous"),
                    "latency_ms": 0.0,
                    "last_seen": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
                    "_order": max_order + idx,
                }
            else:
                # Always float currently alive sessions above historical closed ones
                sessions_map[sid]["_order"] = max_order + idx

        sessions = sorted(sessions_map.values(), key=lambda s: s["_order"], reverse=True)[:25]
        live_pids = {lp["session_id"] for lp in live_proc}
        is_linux_proc = platform.system().lower() == "linux" and os.path.isdir("/proc")
        live_count = 0
        for s in sessions:
            s.pop("_order", None)
            # Only verified live keystroke_collector processes count as CANLI (prevents Linux PID reuse false positives)
            if is_linux_proc:
                alive = s["session_id"] in live_pids
            else:
                alive = True if s["session_id"] in live_pids else None
            s["pid_alive"] = alive
            if alive is True:
                live_count += 1

        cfg = self.get_config()
        anomaly_thresh = float(cfg.get("model", {}).get("anomaly_threshold", 0.75))
        thinking_pause_ms = int(cfg.get("feature_extraction", {}).get("thinking_pause_ms", 2000))
        thinking_cap_ms = int(cfg.get("feature_extraction", {}).get("thinking_pause_cap_ms", 1200))

        latencies_sorted = sorted(latencies)
        median_lat = round(latencies_sorted[len(latencies_sorted) // 2], 2) if latencies_sorted else 0.0
        sla_pass_pct = round(
            100.0 * sum(1 for x in latencies if x < 500.0) / len(latencies), 1
        ) if latencies else 100.0

        hourly_series = [
            {"hour": h, **hourly_counts[h]}
            for h in sorted(hourly_counts.keys())[-8:]
        ]

        return {
            "health": health,
            "policy_summary": {
                "anomaly_threshold": anomaly_thresh,
                "thinking_pause_ms": thinking_pause_ms,
                "thinking_pause_cap_ms": thinking_cap_ms,
            },
            "kpis": {
                "total_events": len(events),
                "active_sessions": len(sessions),
                "live_sessions": live_count,
                "terminations": action_counts["TERMINATE_SESSION"] + action_counts["ISOLATE_IP"],
                "warnings": action_counts["AUDIT_INCREASE"] + action_counts["RATE_LIMIT"],
                "blocked_ip_count": len(fw["blocked_ips"]),
                "enrolled_profiles": len(profiles),
                "median_latency_ms": median_lat,
                "sla_pass_pct": sla_pass_pct,
            },
            "action_counts": dict(action_counts),
            "sessions": sessions,
            "hourly_series": hourly_series,
            "firewall": fw,
            "profiles": profiles,
            "recent_events": list(reversed(events[-60:])),
        }

    def get_session_trace(self, session_id: str, limit: int = 80) -> Dict[str, Any]:
        events = self.read_events(limit=800)
        trace = [ev for ev in events if ev.get("session_id") == session_id][-limit:]
        return {
            "session_id": session_id,
            "count": len(trace),
            "events": trace,
        }
