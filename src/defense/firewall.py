"""
Autonomous Firewall & Network Isolation Module
Executes real-time network layer intervention (iptables / ufw) to isolate
compromised SSH clients, with admin IP whitelist protection and automatic
TTL-based unblocking for safe cloud VPS operation.
"""

import subprocess
import shutil
import threading
from typing import Iterable, List, Optional, Set


class FirewallManager:
    def __init__(
        self,
        backend: str = "iptables",
        chain: str = "INSIDER_DEFENSE",
        whitelist_ips: Optional[Iterable[str]] = None,
        block_duration_minutes: float = 15.0,
    ):
        self.backend = backend
        self.chain = chain
        self.block_duration_minutes = float(block_duration_minutes)
        self.is_linux = shutil.which("iptables") is not None or shutil.which("ufw") is not None
        self.whitelist_ips: Set[str] = {"127.0.0.1", "localhost", "::1"}
        if whitelist_ips:
            for ip in whitelist_ips:
                if ip:
                    self.whitelist_ips.add(str(ip).strip())
        self.blocked_ips: Set[str] = set()
        self._timers = {}
        self._lock = threading.Lock()
        self._init_chain()

    def _init_chain(self):
        if not self.is_linux:
            return

        if self.backend == "iptables":
            try:
                subprocess.run(["iptables", "-N", self.chain], stderr=subprocess.DEVNULL)
                subprocess.run(["iptables", "-C", "INPUT", "-j", self.chain], stderr=subprocess.DEVNULL, check=True)
            except subprocess.CalledProcessError:
                subprocess.run(["iptables", "-I", "INPUT", "1", "-j", self.chain], check=False)

    def _schedule_unblock(self, ip_address: str):
        if self.block_duration_minutes <= 0:
            return
        delay_sec = self.block_duration_minutes * 60.0
        old = self._timers.pop(ip_address, None)
        if old is not None:
            old.cancel()

        def _auto_unblock():
            print(f"[*] TTL expired ({self.block_duration_minutes:.1f}m): Auto-unblocking IP {ip_address}...")
            self.unblock_ip(ip_address)

        timer = threading.Timer(delay_sec, _auto_unblock)
        timer.daemon = True
        self._timers[ip_address] = timer
        timer.start()

    def update_policy(
        self,
        whitelist_ips: Optional[Iterable[str]] = None,
        block_duration_minutes: Optional[float] = None,
    ):
        """Hot-reloads admin whitelist and auto-unblock TTL from config.yaml."""
        with self._lock:
            if whitelist_ips is not None:
                updated: Set[str] = {"127.0.0.1", "localhost", "::1"}
                for ip in whitelist_ips:
                    if ip:
                        updated.add(str(ip).strip())
                self.whitelist_ips = updated
            if block_duration_minutes is not None:
                self.block_duration_minutes = float(block_duration_minutes)

    def _is_blocked_in_kernel(self, ip_address: str) -> bool:
        """
        Queries real Linux iptables chain (`-C`) so external CLI unblocks
        (`sudo insider-defense unblock <ip>`) never leave stale state in RAM.
        """
        if not self.is_linux or self.backend != "iptables":
            return ip_address in self.blocked_ips
        res = subprocess.run(
            ["iptables", "-C", self.chain, "-s", ip_address, "-j", "DROP"],
            stderr=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            check=False,
        )
        in_kernel = res.returncode == 0
        if not in_kernel:
            self.blocked_ips.discard(ip_address)
        return in_kernel

    def block_ip(self, ip_address: str) -> bool:
        """
        Instantly drops all inbound traffic from suspected attacker IP.
        Refuses to block loopback or whitelisted admin IPs.
        Verifies live kernel iptables state to stay synced with CLI/Web unblocks.
        Schedules automatic TTL unblocking if block_duration_minutes > 0.
        """
        ip_address = (ip_address or "").strip()
        if not ip_address or ip_address in self.whitelist_ips:
            print(f"[!] Refusing to block protected/whitelisted IP: {ip_address}")
            return False

        with self._lock:
            if self._is_blocked_in_kernel(ip_address):
                return True

            print(f"[!] AUTONOMOUS ACTION: Isolating attacker IP {ip_address} via {self.backend} (TTL={self.block_duration_minutes:.0f}m)...")

            if not self.is_linux:
                print(f"[DRY-RUN / NON-LINUX] Firewall block for IP: {ip_address}")
                self.blocked_ips.add(ip_address)
                self._schedule_unblock(ip_address)
                return True

            try:
                if self.backend == "iptables":
                    cmd = ["iptables", "-I", self.chain, "1", "-s", ip_address, "-j", "DROP"]
                    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
                    if res.returncode == 0:
                        self.blocked_ips.add(ip_address)
                        self._schedule_unblock(ip_address)
                    return res.returncode == 0
                elif self.backend == "ufw":
                    cmd = ["ufw", "deny", "from", ip_address]
                    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
                    if res.returncode == 0:
                        self.blocked_ips.add(ip_address)
                        self._schedule_unblock(ip_address)
                    return res.returncode == 0
            except Exception as e:
                print(f"[-] Firewall rule application failed: {e}")
                return False

        return False

    def unblock_ip(self, ip_address: str) -> bool:
        ip_address = (ip_address or "").strip()
        with self._lock:
            timer = self._timers.pop(ip_address, None)
            if timer is not None:
                timer.cancel()

            if not self.is_linux:
                self.blocked_ips.discard(ip_address)
                return True
            try:
                if self.backend == "iptables":
                    subprocess.run(["iptables", "-D", self.chain, "-s", ip_address, "-j", "DROP"], check=False)
                    self.blocked_ips.discard(ip_address)
                    return True
                elif self.backend == "ufw":
                    subprocess.run(["ufw", "delete", "deny", "from", ip_address], check=False)
                    self.blocked_ips.discard(ip_address)
                    return True
            except Exception:
                return False
        return False

    def unblock_all(self) -> bool:
        with self._lock:
            for timer in self._timers.values():
                timer.cancel()
            self._timers.clear()
            self.blocked_ips.clear()
            if not self.is_linux:
                return True
            if self.backend == "iptables":
                res = subprocess.run(["iptables", "-F", self.chain], check=False)
                return res.returncode == 0
        return True

    def list_blocked_ips(self) -> List[str]:
        if not self.is_linux:
            return sorted(self.blocked_ips)
        if self.backend == "iptables":
            try:
                res = subprocess.run(["iptables", "-L", self.chain, "-n"], capture_output=True, text=True, check=False)
                ips = []
                for line in res.stdout.splitlines():
                    parts = line.split()
                    if len(parts) >= 4 and parts[0] == "DROP":
                        ips.append(parts[3])
                return ips
            except Exception:
                return sorted(self.blocked_ips)
        return sorted(self.blocked_ips)
