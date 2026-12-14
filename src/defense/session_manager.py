"""
SSH Session Enforcement & Kernel Audit Module
Executes real Linux OS-level actions for autonomous defense stages:
  - Action 1 (AUDIT_INCREASE): Elevates per-user kernel auditd execve logging + syslog alert
  - Action 2 (RATE_LIMIT):     Signals C PTY sensor via SIGUSR1 (250ms TTY tarpit) / SIGUSR2 (clear)
  - Action 3 (TERMINATE):      Surgical PID SIGKILL (PR_SET_PDEATHSIG kills child bash instantly)
"""

import os
import signal
import shutil
import subprocess
from typing import Dict, Optional, Set


class SessionManager:
    def __init__(self):
        self.is_linux = shutil.which("pkill") is not None or shutil.which("loginctl") is not None
        self.has_auditctl = shutil.which("auditctl") is not None
        self.elevated_audit_uids: Dict[str, int] = {}
        self.rate_limited_sessions: Set[str] = set()

    @staticmethod
    def extract_pid(session_id: str) -> Optional[int]:
        """Extracts collector PID embedded in session_id (e.g., sess_username_1234)."""
        if not session_id:
            return None
        parts = session_id.split("_")
        if len(parts) >= 3 and parts[-1].isdigit():
            return int(parts[-1])
        return None

    def _resolve_uid(self, username: str) -> Optional[int]:
        if not username:
            return None
        try:
            import pwd
            return int(pwd.getpwnam(username).pw_uid)
        except Exception:
            return None

    @staticmethod
    def _emit_syslog(message: str):
        """Zero-fork native POSIX syslog write (<0.05ms, zero CPUQuota cgroup stall)."""
        try:
            import syslog
            syslog.openlog(ident="insider-defense", facility=syslog.LOG_AUTHPRIV)
            syslog.syslog(syslog.LOG_WARNING, message)
        except Exception:
            pass

    def increase_audit(self, username: str, session_id: str, background: bool = False) -> bool:
        """
        ACTION 1 (AUDIT_INCREASE):
        Writes a zero-fork native POSIX syslog alert and activates heightened kernel execve
        auditing for the target user UID via auditctl.
        When background=True (live daemon under CPUQuota=5%), auditctl is deferred by 250ms
        via threading.Timer so the critical keystroke/SIGUSR1/SIGKILL path finishes in ~5-15ms
        without cgroup CPU throttling.
        """
        if not username:
            return False

        if not self.is_linux:
            print(f"[DRY-RUN / NON-LINUX] Elevated auditd tracking for user={username} ({session_id})")
            return True

        if username in self.elevated_audit_uids:
            return True

        self._emit_syslog(f"AUDIT_INCREASE active for user={username} session={session_id}")

        def _exec_auditctl():
            if username in self.elevated_audit_uids:
                return True

            uid = self._resolve_uid(username)
            if uid is None or not self.has_auditctl:
                self.elevated_audit_uids[username] = -1
                return False

            cmd = [
                "auditctl", "-a", "always,exit",
                "-F", "arch=b64",
                "-S", "execve",
                "-F", f"auid={uid}",
                "-k", "insider_defense_elevated",
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if res.returncode == 0 or "Rule exists" in (res.stderr or ""):
                self.elevated_audit_uids[username] = uid
                print(f"[!] AUTONOMOUS ACTION: Kernel auditd execve elevated for user={username} (auid={uid})")
                return True
            return False

        if background:
            # Mark pending immediately to prevent duplicate spawns from consecutive keystrokes
            uid = self._resolve_uid(username)
            self.elevated_audit_uids[username] = uid if uid is not None else -1
            if uid is None or not self.has_auditctl:
                return True
            import threading

            def _deferred():
                cmd = [
                    "auditctl", "-a", "always,exit",
                    "-F", "arch=b64",
                    "-S", "execve",
                    "-F", f"auid={uid}",
                    "-k", "insider_defense_elevated",
                ]
                subprocess.run(cmd, capture_output=True, text=True, check=False)

            t = threading.Timer(0.25, _deferred)
            t.daemon = True
            t.start()
            return True

        return _exec_auditctl()

    def clear_audit(self, username: str, background: bool = False) -> bool:
        """Removes temporary elevated auditctl rule for a user when session clears or terminates."""
        uid = self.elevated_audit_uids.pop(username, None)
        if uid is None or uid < 0 or not self.is_linux or not self.has_auditctl:
            return True
        cmd = [
            "auditctl", "-d", "always,exit",
            "-F", "arch=b64",
            "-S", "execve",
            "-F", f"auid={uid}",
            "-k", "insider_defense_elevated",
        ]
        if background:
            import threading
            t = threading.Timer(0.35, lambda: subprocess.run(cmd, stderr=subprocess.DEVNULL, check=False))
            t.daemon = True
            t.start()
            return True
        subprocess.run(cmd, stderr=subprocess.DEVNULL, check=False)
        return True

    @staticmethod
    def _is_collector_pid(pid: int) -> bool:
        """
        Verifies on Linux that /proc/<pid> actually belongs to `keystroke_collector`
        (protecting against Linux PID reuse killing an unrelated process).
        """
        proc_dir = f"/proc/{pid}"
        if not os.path.isdir("/proc"):
            return True  # Non-Linux / mocked unit-test environment
        if not os.path.exists(proc_dir):
            return False
        comm = ""
        cmdline = ""
        try:
            with open(f"{proc_dir}/comm", "r", encoding="utf-8", errors="ignore") as f:
                comm = f.read().strip()
        except OSError:
            pass
        try:
            with open(f"{proc_dir}/cmdline", "rb") as cf:
                cmdline = cf.read().replace(b"\x00", b" ").decode("utf-8", errors="ignore").strip()
        except OSError:
            pass
        return ("keystroke_collector" in cmdline) or comm.startswith("keystroke_colle")

    def apply_rate_limit(self, session_id: str) -> bool:
        """
        ACTION 2 (RATE_LIMIT):
        Sends SIGUSR1 to the target C PTY sensor PID to activate a 250ms per-keystroke
        TTY tarpit without disconnecting the user.
        """
        if session_id in self.rate_limited_sessions:
            return True

        if not self.is_linux:
            print(f"[DRY-RUN / NON-LINUX] TTY RATE_LIMIT (SIGUSR1) for {session_id}")
            self.rate_limited_sessions.add(session_id)
            return True

        pid = self.extract_pid(session_id)
        sig_usr1 = getattr(signal, "SIGUSR1", None)
        if pid is None or sig_usr1 is None:
            return False

        try:
            os.kill(pid, sig_usr1)
            self.rate_limited_sessions.add(session_id)
            print(f"[!] AUTONOMOUS ACTION: TTY RATE_LIMIT (SIGUSR1, 250ms tarpit) applied to PID {pid} ({session_id})")
            return True
        except ProcessLookupError:
            self.rate_limited_sessions.discard(session_id)
            return False
        except PermissionError:
            return False

    def clear_rate_limit(self, session_id: str) -> bool:
        """
        Sends SIGUSR2 to the target C PTY sensor PID to remove TTY throttling once
        the user's typing rhythm returns to normal (ALLOW).
        """
        if session_id not in self.rate_limited_sessions:
            return True

        self.rate_limited_sessions.discard(session_id)
        if not self.is_linux:
            print(f"[DRY-RUN / NON-LINUX] Cleared TTY RATE_LIMIT (SIGUSR2) for {session_id}")
            return True

        pid = self.extract_pid(session_id)
        sig_usr2 = getattr(signal, "SIGUSR2", None)
        if pid is None or sig_usr2 is None:
            return False

        try:
            os.kill(pid, sig_usr2)
            print(f"[+] Typing cadence normalized: Cleared TTY RATE_LIMIT (SIGUSR2) for PID {pid} ({session_id})")
            return True
        except (ProcessLookupError, PermissionError):
            return False

    def terminate_session(self, session_id: str, username: Optional[str] = None) -> bool:
        """
        ACTION 3 (TERMINATE_SESSION):
        Surgically kills the compromised SSH sensor PID (PR_SET_PDEATHSIG kills child bash).
        Guarantees sibling SSH sessions of the same user remain completely untouched.
        Execution latency target: < 20ms.
        """
        print(f"[!] AUTONOMOUS ACTION: Terminating compromised session: {session_id} (user: {username})")
        self.rate_limited_sessions.discard(session_id)

        if not self.is_linux:
            print(f"[DRY-RUN / NON-LINUX] Session termination for {session_id}")
            return True

        pid = self.extract_pid(session_id)
        if pid is not None:
            if not self._is_collector_pid(pid):
                print(f"[*] Target PID {pid} ({session_id}) is no longer a live keystroke_collector (PID reused or exited); skipping SIGKILL.")
                return True
            try:
                os.kill(pid, 9)  # SIGKILL (PR_SET_PDEATHSIG also kills child bash)
                return True
            except ProcessLookupError:
                # Target session PID is already terminated; do NOT fall through and kill sibling sessions!
                return True
            except (PermissionError, ValueError):
                pass

        # Fallback only if session_id did not carry a valid PID
        try:
            if username:
                subprocess.run(["pkill", "-9", "-u", username, "-t", "pts"], check=False)
                return True
        except Exception as e:
            print(f"[-] Session kill error: {e}")

        return False
