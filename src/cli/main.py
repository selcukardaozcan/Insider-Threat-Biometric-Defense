"""
Global Unified CLI for Autonomous Insider Threat Biometric Defense (`insider-defense`).

Subcommands:
  serve       Start/install 7/24 systemd daemon (CPUQuota=5%) or run in --foreground
  status      Show service health, RAM/CPU quota, enrolled user profiles, blocked IPs & recent alerts
  enroll      Record a 1-minute personal behavioral biometric profile for any Linux user
  unblock     Unblock a specific IP or flush all IPs from INSIDER_DEFENSE chain
  whitelist   Add an admin/Tailscale IP to firewall.whitelist_ips (prevents VPS self-lockout)
  add-tester  Safely create a restricted non-sudo Linux SSH test user (for multi-user VPS trials)
  logs        View or follow live defense daemon logs
  siem        Install lightweight Wazuh Manager 4.x SIEM + 100200-100203 rules + auditd
  test        Run automated pytest security & equivalence test suite
  uninstall   Stop daemon and cleanly remove systemd service, SSH hook, and iptables chain
"""

import os
import sys
import json
import subprocess
import argparse
import yaml

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CONFIG_PATH = os.path.join(BASE_DIR, "config", "config.yaml")
PROFILES_DIR = os.path.join(BASE_DIR, "checkpoints", "profiles")
ALERTS_FILE = "/var/log/insider_defense/alerts.json"


def _require_root(cmd_name: str):
    if hasattr(os, "geteuid") and os.geteuid() != 0:
        print(f"[-] '{cmd_name}' komutu root yetkisi gerektirir: sudo insider-defense {cmd_name}")
        sys.exit(1)


def _run(cmd, check=False):
    return subprocess.run(cmd, check=check)


def _capture(cmd) -> str:
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        return res.stdout.strip()
    except Exception:
        return ""


def cmd_serve(args):
    _require_root("serve")
    if args.foreground:
        print("[*] Ön planda (foreground) otonom savunma daemon'ı başlatılıyor...")
        os.execv(sys.executable, [sys.executable, "-m", "src.defense.orchestrator", "--config", CONFIG_PATH])
    else:
        installer = os.path.join(BASE_DIR, "scripts", "install_systemd.sh")
        sys.exit(_run(["bash", installer]).returncode)


def cmd_status(args):
    print("===================================================================")
    print("  AUTONOMOUS INSIDER THREAT BIOMETRIC DEFENSE — SİSTEM DURUMU")
    print("===================================================================")

    # 1. systemd Service Health
    active = _capture(["systemctl", "is-active", "insider-defense.service"]) or "unknown"
    props = _capture([
        "systemctl", "show", "insider-defense.service",
        "-p", "MainPID", "-p", "MemoryCurrent", "-p", "CPUQuotaPerSecUSec"
    ])
    kv = dict(line.split("=", 1) for line in props.splitlines() if "=" in line)
    mem_raw = kv.get("MemoryCurrent", "0")
    mem_mb = (int(mem_raw) / (1024 * 1024)) if mem_raw.isdigit() else 0.0
    sock_ok = "AKTİF" if os.path.exists("/var/run/insider_sensor.sock") else "YOK"

    print(f"  Servis Durumu   : {active.upper()} (PID: {kv.get('MainPID', '-')})")
    print(f"  Kaynak Kullanımı: RAM {mem_mb:.1f} MB (< 512 MB) | CPU Kotası: {kv.get('CPUQuotaPerSecUSec', '50ms')} (%5)")
    print(f"  Sensör Soketi   : /var/run/insider_sensor.sock [{sock_ok}]")

    # 2. SIEM & Auditd
    audit_st = _capture(["systemctl", "is-active", "auditd"]) or "inactive"
    wazuh_st = _capture(["systemctl", "is-active", "wazuh-manager"]) or "not-installed"
    print(f"  auditd / Wazuh  : auditd={audit_st} | wazuh-manager={wazuh_st}")

    # 3. Enrolled Multi-User Profiles
    profiles = []
    if os.path.isdir(PROFILES_DIR):
        profiles = sorted(f[:-4] for f in os.listdir(PROFILES_DIR) if f.endswith(".npz"))
    print(f"  Kayıtlı Profiller ({len(profiles)}): {', '.join(profiles) if profiles else '(yalnızca varsayılan edge_models.npz)'}")

    # 4. Whitelist & Blocked IPs
    wl = []
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
        wl = cfg.get("firewall", {}).get("whitelist_ips", [])
    print(f"  Beyaz Liste IP  : {', '.join(str(x) for x in wl) if wl else '127.0.0.1'}")

    ipt = _capture(["iptables", "-L", "INSIDER_DEFENSE", "-n"])
    blocked = []
    for line in ipt.splitlines():
        parts = line.split()
        if len(parts) >= 4 and parts[0] == "DROP":
            blocked.append(parts[3])
    print(f"  Bloklu IP'ler   : {', '.join(blocked) if blocked else 'Yok (Temiz)'}")

    # 5. Last 5 Alerts
    print("\n  --- Son 5 Güvenlik Olayı (/var/log/insider_defense/alerts.json) ---")
    if os.path.exists(ALERTS_FILE):
        try:
            with open(ALERTS_FILE, "r", encoding="utf-8") as f:
                lines = f.readlines()[-5:]
            for ln in lines:
                d = json.loads(ln)
                prof = d.get("extra", {}).get("profile", "-")
                print(
                    f"  [{d.get('timestamp', '')}] user={d.get('user')} ({prof}) | "
                    f"ip={d.get('src_ip')} | risk={d.get('risk_score'):.3f} | "
                    f"action={d.get('action_taken')} | {d.get('latency_ms')}ms"
                )
        except Exception as e:
            print(f"  (Log okunamadı: {e})")
    else:
        print("  (Henüz alarm kaydı yok)")
    print("===================================================================")


def cmd_enroll(args):
    script = os.path.join(BASE_DIR, "scripts", "enroll_user.py")
    cmd = [sys.executable, script, "--user", args.user, "--epochs", str(args.epochs)]
    if args.set_default:
        cmd.append("--set-default")
    if args.from_file:
        cmd.extend(["--from-file", args.from_file])
    sys.exit(_run(cmd).returncode)


def cmd_unblock(args):
    _require_root("unblock")
    if args.all or not args.ip:
        _run(["iptables", "-F", "INSIDER_DEFENSE"])
        print("[+] INSIDER_DEFENSE zincirindeki tüm IP engelleri kaldırıldı.")
    else:
        _run(["iptables", "-D", "INSIDER_DEFENSE", "-s", args.ip, "-j", "DROP"])
        print(f"[+] {args.ip} adresi INSIDER_DEFENSE zincirinden çıkarıldı.")


def cmd_whitelist(args):
    _require_root("whitelist")
    ip = args.ip.strip()
    cfg = {}
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
    fw = cfg.setdefault("firewall", {})
    wl = fw.setdefault("whitelist_ips", ["127.0.0.1", "::1"])
    if ip not in wl:
        wl.append(ip)
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            yaml.safe_dump(cfg, f, sort_keys=False, allow_unicode=True)
        print(f"[+] Yönetici IP beyaz listeye eklendi: {ip}")
        print("[*] Değişikliğin aktif olması için servis yenileniyor...")
        _run(["systemctl", "restart", "insider-defense.service"])
    else:
        print(f"[*] {ip} zaten beyaz listede.")


def cmd_add_tester(args):
    _require_root("add-tester")
    uname = "".join(c for c in args.username if c.isalnum() or c in ("_", "-"))
    if not uname:
        print("[-] Geçersiz kullanıcı adı.")
        sys.exit(1)
    res = _run(["id", uname])
    if res.returncode == 0:
        print(f"[*] Kullanıcı '{uname}' zaten mevcut.")
    else:
        _run(["useradd", "-m", "-s", "/bin/bash", uname], check=True)
        print(f"[+] Kısıtlı (sudo yetkisiz) test kullanıcısı oluşturuldu: {uname}")
        print(f"[*] Lütfen '{uname}' için parola belirleyin:")
        _run(["passwd", uname], check=True)
    print(f"[*] Arkadaşınız SSH ile bağlandıktan sonra profilini kaydetmek için:")
    print(f"    insider-defense enroll --user {uname}")


def cmd_logs(args):
    cmd = ["journalctl", "-u", "insider-defense.service", "-n", str(args.lines), "--no-pager"]
    if args.follow:
        cmd = ["journalctl", "-u", "insider-defense.service", "-f"]
    sys.exit(_run(cmd).returncode)


def cmd_siem(args):
    _require_root("siem")
    script = os.path.join(BASE_DIR, "scripts", "install_wazuh_siem.sh")
    sys.exit(_run(["bash", script]).returncode)


def cmd_test(args):
    tests_dir = os.path.join(BASE_DIR, "tests")
    sys.exit(_run([sys.executable, "-m", "pytest", "-v", tests_dir]).returncode)


def cmd_uninstall(args):
    _require_root("uninstall")
    print("[*] insider-defense servisi, SSH kancası ve iptables zinciri kaldırılıyor...")
    _run(["systemctl", "disable", "--now", "insider-defense.service"])
    for path in (
        "/etc/systemd/system/insider-defense.service",
        "/etc/profile.d/insider_defense_hook.sh",
        "/etc/audit/rules.d/insider_defense.rules",
        "/usr/local/bin/insider-defense",
        "/usr/local/libexec/insider-defense/keystroke_collector",
    ):
        if os.path.exists(path):
            os.remove(path)
    _run(["systemctl", "daemon-reload"])
    _run(["iptables", "-D", "INPUT", "-j", "INSIDER_DEFENSE"])
    _run(["iptables", "-F", "INSIDER_DEFENSE"])
    _run(["iptables", "-X", "INSIDER_DEFENSE"])
    print("[+] Kaldırma işlemi temizce tamamlandı.")


def main():
    parser = argparse.ArgumentParser(
        prog="insider-defense",
        description="Autonomous Insider Threat Biometric Defense CLI (Linux SSH/SIEM)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_serve = sub.add_parser("serve", help="Start/install 7/24 systemd daemon (CPUQuota=5%)")
    p_serve.add_argument("--foreground", action="store_true", help="Run interactively in foreground")
    p_serve.set_defaults(func=cmd_serve)

    p_status = sub.add_parser("status", help="Show live daemon, profile, firewall & alert status")
    p_status.set_defaults(func=cmd_status)

    p_enroll = sub.add_parser("enroll", help="Enroll personal biometric profile for a user")
    p_enroll.add_argument("--user", default=os.environ.get("USER", "ardaozcan"))
    p_enroll.add_argument("--epochs", type=int, default=20)
    p_enroll.add_argument("--set-default", action="store_true")
    p_enroll.add_argument("--from-file", default="")
    p_enroll.set_defaults(func=cmd_enroll)

    p_unblock = sub.add_parser("unblock", help="Remove IP block from INSIDER_DEFENSE iptables chain")
    p_unblock.add_argument("ip", nargs="?", default="", help="IP address to unblock")
    p_unblock.add_argument("--all", action="store_true", help="Flush all blocked IPs")
    p_unblock.set_defaults(func=cmd_unblock)

    p_wl = sub.add_parser("whitelist", help="Whitelist an admin IP so it can never be blocked")
    p_wl.add_argument("ip", help="Admin or Tailscale IP address")
    p_wl.set_defaults(func=cmd_whitelist)

    p_tester = sub.add_parser("add-tester", help="Create a safe non-sudo Linux user for multi-user VPS tests")
    p_tester.add_argument("username", help="New Linux username (e.g. tester1)")
    p_tester.set_defaults(func=cmd_add_tester)

    p_logs = sub.add_parser("logs", help="Show or follow insider-defense systemd logs")
    p_logs.add_argument("-n", "--lines", type=int, default=30)
    p_logs.add_argument("-f", "--follow", action="store_true")
    p_logs.set_defaults(func=cmd_logs)

    p_siem = sub.add_parser("siem", help="Install lightweight Wazuh Manager 4.x SIEM + auditd rules")
    p_siem.set_defaults(func=cmd_siem)

    p_test = sub.add_parser("test", help="Run automated pytest test suite")
    p_test.set_defaults(func=cmd_test)

    p_uninst = sub.add_parser("uninstall", help="Cleanly remove service, SSH hook, and firewall rules")
    p_uninst.set_defaults(func=cmd_uninstall)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
