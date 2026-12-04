#!/usr/bin/env bash
# Portable systemd installer for Autonomous Insider Threat Defense Daemon
# Automatically configures WorkingDirectory/ExecStart to the current repository path,
# enforces CPUQuota=5% and 7/24 auto-restart, and verifies live resource usage.

set -euo pipefail

if [ "$EUID" -ne 0 ]; then
    echo "[-] Lütfen sudo ile çalıştırın: sudo bash scripts/install_systemd.sh"
    exit 1
fi

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TEMPLATE="$PROJECT_DIR/config/systemd/insider-defense.service"
TARGET="/etc/systemd/system/insider-defense.service"

if [ ! -x "$PROJECT_DIR/venv/bin/python3" ]; then
    echo "[-] Python venv bulunamadı: $PROJECT_DIR/venv/bin/python3"
    exit 1
fi

echo "[*] Proje dizini algılandı: $PROJECT_DIR"
mkdir -p /var/log/insider_defense

# Render portable unit file with detected repository path
sed "s|/opt/insider_defense|$PROJECT_DIR|g" "$TEMPLATE" > "$TARGET"
chmod 644 "$TARGET"

echo "[*] systemd servisi yükleniyor ve başlatılıyor..."
systemctl daemon-reload
systemctl enable insider-defense.service
systemctl restart insider-defense.service

sleep 4

echo ""
echo "=== SERVİS DURUMU (systemctl status) ==="
systemctl status insider-defense.service --no-pager -l || true

echo ""
echo "=== KAYNAK KOTALARI (CPUQuota & Memory) ==="
systemctl show insider-defense.service -p CPUQuotaPerSecUSec -p MemoryCurrent -p MemoryHigh -p MemoryMax -p ActiveState -p MainPID

echo ""
echo "=== SON LOGLAR (journalctl) ==="
journalctl -u insider-defense.service -n 15 --no-pager
