"""
Global Unified CLI for Autonomous Insider Threat Biometric Defense (`insider-defense`).

Subcommands:
  serve       Start/install 7/24 systemd daemon (CPUQuota=5%) or run in --foreground
  status      Show service health, RAM/CPU quota, enrolled user profiles, blocked IPs & recent alerts
  mode        Switch live defense_mode (autonomous | monitor) via config.yaml hot-reload
  enroll      Record a 1-minute personal behavioral biometric profile for any Linux user
  retrain-all Retrain all enrolled users in data/enrollment_*.json against each other (real cross-human)
  unblock     Unblock a specific IP or flush all IPs from INSIDER_DEFENSE chain
  whitelist   Add an admin/Tailscale IP to firewall.whitelist_ips (hot-reloaded, prevents VPS lockout)
  add-tester  Safely create a restricted non-sudo Linux SSH test user (for multi-user VPS trials)
  logs        View or follow live defense daemon logs
  ui          Launch live SENTINEL-AI SOC Web Console (FastAPI + SSE, default 127.0.0.1:8443)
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

    # 2. SIEM, Auditd & Web UI Daemon
    audit_st = _capture(["systemctl", "is-active", "auditd"]) or "inactive"
    wazuh_st = _capture(["systemctl", "is-active", "wazuh-manager"]) or "not-installed"
    ui_st = _capture(["systemctl", "is-active", "insider-defense-ui.service"]) or "inactive"
    print(f"  auditd / Wazuh  : auditd={audit_st} | wazuh-manager={wazuh_st} | web-ui={ui_st}")

    # 3. Enrolled Multi-User Profiles
    profiles = []
    if os.path.isdir(PROFILES_DIR):
        profiles = sorted(f[:-4] for f in os.listdir(PROFILES_DIR) if f.endswith(".npz"))
    print(f"  Kayıtlı Profiller ({len(profiles)}): {', '.join(profiles) if profiles else '(yalnızca varsayılan edge_models.npz)'}")

    # 4. Defense Mode, Whitelist & Blocked IPs
    wl = []
    defense_mode = "autonomous"
    unenrolled_policy = "monitor"
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
        wl = cfg.get("firewall", {}).get("whitelist_ips", [])
        defense_mode = cfg.get("system", {}).get("defense_mode", "autonomous")
        unenrolled_policy = cfg.get("system", {}).get("unenrolled_policy", "monitor")
    print(f"  Savunma Modu    : {defense_mode.upper()} | Kayıtsız Kullanıcı: {unenrolled_policy}")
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


def cmd_mode(args):
    _require_root("mode")
    cfg = {}
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
    sys_cfg = cfg.setdefault("system", {})
    sys_cfg["defense_mode"] = args.mode
    if args.unenrolled:
        sys_cfg["unenrolled_policy"] = args.unenrolled
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        yaml.safe_dump(cfg, f, sort_keys=False, allow_unicode=True)
    print(f"[+] Savunma modu güncellendi: defense_mode={sys_cfg['defense_mode']}, unenrolled_policy={sys_cfg.get('unenrolled_policy', 'monitor')}")
    print("[*] Çalışan daemon 2 saniye içinde kesintisiz sıcak-yükleme (hot-reload) yapacaktır.")


def cmd_retrain_all(args):
    data_dir = os.path.join(BASE_DIR, "data")
    script = os.path.join(BASE_DIR, "scripts", "enroll_user.py")
    if not os.path.isdir(data_dir):
        print("[-] data/ dizini bulunamadı. Önce 'insider-defense enroll --user <isim>' çalıştırın.")
        sys.exit(1)
    files = sorted(
        f for f in os.listdir(data_dir)
        if f.startswith("enrollment_") and f.endswith(".json")
    )
    if not files:
        print("[-] Kayıtlı enrollment_*.json profili bulunamadı.")
        sys.exit(1)
    print(f"[*] {len(files)} gerçek kullanıcı profili karşılıklı (cross-human) yeniden eğitiliyor...")
    for fname in files:
        uname = fname[len("enrollment_"):-len(".json")]
        fpath = os.path.join(data_dir, fname)
        print(f"\n--- Profil eğitiliyor: {uname} ({fpath}) ---")
        res = _run([sys.executable, script, "--user", uname, "--from-file", fpath, "--epochs", str(args.epochs)])
        if res.returncode != 0:
            print(f"[-] {uname} eğitimi hata ile sonlandı (kod={res.returncode}).")
            sys.exit(res.returncode)
    print("\n[+] Tüm çok kullanıcılı profiller güncellendi ve daemon tarafından otomatik sıcak-yüklenecek.")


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
        print("[*] Çalışan daemon 2 saniye içinde kesintisiz sıcak-yükleme (hot-reload) yapacaktır.")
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


def cmd_ui(args):
    if args.stop:
        _require_root("ui --stop")
        _run(["systemctl", "disable", "--now", "insider-defense-ui.service"])
        print("[+] SENTINEL-AI Web Konsolu arka plan servisi durduruldu.")
        return

    if args.set_password:
        import getpass
        from src.web.auth import AuthStore
        users_file = os.path.join(BASE_DIR, "config", "web_users.json")
        store = AuthStore(users_file=users_file)
        pw1 = getpass.getpass(f"Yeni parola ({args.set_password}, en az 6 karakter): ")
        pw2 = getpass.getpass("Yeni parola (tekrar): ")
        if pw1 != pw2:
            print("[-] Parolalar eşleşmiyor.")
            sys.exit(1)
        if not store.set_password(args.set_password, pw1):
            print("[-] Parola en az 6 karakter olmalıdır.")
            sys.exit(1)
        print(f"[+] '{args.set_password}' kullanıcısının web panel parolası güncellendi.")
        return

    try:
        import uvicorn
    except ImportError:
        print("[-] FastAPI/Uvicorn kurulu değil. Kurmak için:")
        print(f"    {sys.executable} -m pip install fastapi uvicorn httpx")
        sys.exit(1)

    if args.daemon:
        _require_root("ui --daemon")
        tmpl_path = os.path.join(BASE_DIR, "config", "systemd", "insider-defense-ui.service")
        target = "/etc/systemd/system/insider-defense-ui.service"
        if not os.path.exists(tmpl_path):
            print(f"[-] Şablon bulunamadı: {tmpl_path}")
            sys.exit(1)
        with open(tmpl_path, "r", encoding="utf-8") as f:
            unit_txt = f.read()
        unit_txt = unit_txt.replace("/opt/insider_defense", BASE_DIR)
        unit_txt = unit_txt.replace("--host 127.0.0.1 --port 8443", f"--host {args.host} --port {args.port}")
        with open(target, "w", encoding="utf-8", newline="\n") as f:
            f.write(unit_txt)
        _run(["systemctl", "daemon-reload"])
        _run(["systemctl", "enable", "--now", "insider-defense-ui.service"])
        _run(["systemctl", "restart", "insider-defense-ui.service"])
        print(f"[+] SENTINEL-AI Web Konsolu 7/24 systemd servisi olarak başlatıldı: http://{args.host}:{args.port}")
        print(f"[*] SSH Tüneli: ssh -N -L {args.port}:127.0.0.1:{args.port} <kullanici>@<sunucu-ip>")
        print("[*] Durdurmak için: sudo insider-defense ui --stop")
        return

    print("===================================================================")
    print("  SENTINEL-AI CANLI SOC WEB KONSOLU BAŞLATILIYOR")
    print("===================================================================")
    print(f"  Adres      : http://{args.host}:{args.port}")
    if args.host == "127.0.0.1":
        print(f"  SSH Tüneli : ssh -N -L {args.port}:127.0.0.1:{args.port} <kullanici>@<sunucu-ip>")
    print("  7/24 Mod   : sudo insider-defense ui --daemon")
    print("  Varsayılan : admin / sentinel-admin (Mühendis) | analyst / sentinel-analyst (Salt-Okunur)")
    print("  Parola Değ.: sudo insider-defense ui --set-password admin")
    print("===================================================================")
    uvicorn.run(
        "src.web.app:app",
        host=args.host,
        port=args.port,
        log_level="info",
        timeout_graceful_shutdown=2,
    )


def cmd_siem(args):
    _require_root("siem")
    script = os.path.join(BASE_DIR, "scripts", "install_wazuh_siem.sh")
    sys.exit(_run(["bash", script]).returncode)


def cmd_test(args):
    tests_dir = os.path.join(BASE_DIR, "tests")
    sys.exit(_run([sys.executable, "-m", "pytest", "-v", tests_dir]).returncode)


def cmd_uninstall(args):
    _require_root("uninstall")
    print("[*] insider-defense servisi, web paneli, SSH kancası ve iptables zinciri kaldırılıyor...")
    _run(["systemctl", "disable", "--now", "insider-defense.service"])
    _run(["systemctl", "disable", "--now", "insider-defense-ui.service"])
    for path in (
        "/etc/systemd/system/insider-defense.service",
        "/etc/systemd/system/insider-defense-ui.service",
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

    p_mode = sub.add_parser("mode", help="Switch live defense_mode (autonomous | monitor) without restart")
    p_mode.add_argument("mode", choices=["autonomous", "monitor", "simulation"], help="Defense enforcement mode")
    p_mode.add_argument("--unenrolled", choices=["monitor", "default_model"], default="", help="Policy for unenrolled users")
    p_mode.set_defaults(func=cmd_mode)

    p_enroll = sub.add_parser("enroll", help="Enroll personal biometric profile for a user")
    p_enroll.add_argument("--user", default=os.environ.get("USER", "ardaozcan"))
    p_enroll.add_argument("--epochs", type=int, default=20)
    p_enroll.add_argument("--set-default", action="store_true")
    p_enroll.add_argument("--from-file", default="")
    p_enroll.set_defaults(func=cmd_enroll)

    p_retrain = sub.add_parser("retrain-all", help="Retrain all enrolled users with real cross-human impostors")
    p_retrain.add_argument("--epochs", type=int, default=20)
    p_retrain.set_defaults(func=cmd_retrain_all)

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

    p_ui = sub.add_parser("ui", help="Launch live SENTINEL-AI SOC Web Console (FastAPI + SSE)")
    p_ui.add_argument("--host", default="127.0.0.1", help="Bind host (default 127.0.0.1; use SSH tunnel or 0.0.0.0)")
    p_ui.add_argument("--port", type=int, default=8443, help="Bind port (default 8443)")
    p_ui.add_argument("--daemon", action="store_true", help="Install & run Web Console 7/24 as a systemd service")
    p_ui.add_argument("--stop", action="store_true", help="Stop & disable the 7/24 Web Console systemd service")
    p_ui.add_argument("--set-password", default="", help="Change password for a web user (e.g. admin or analyst)")
    p_ui.set_defaults(func=cmd_ui)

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
