#!/usr/bin/env bash
# Portable systemd installer for Autonomous Insider Threat Defense Daemon
# Automatically configures WorkingDirectory/ExecStart to the current repository path,
# enforces CPUQuota=5% and 7/24 auto-restart, and waits until the Unix socket is ready.

set -euo pipefail

if [ "$EUID" -ne 0 ]; then
    echo "[-] Lütfen sudo ile çalıştırın: sudo bash scripts/install_systemd.sh"
    exit 1
fi

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TEMPLATE="$PROJECT_DIR/config/systemd/insider-defense.service"
TARGET="/etc/systemd/system/insider-defense.service"
SOCK="/var/run/insider_sensor.sock"

if [ ! -x "$PROJECT_DIR/venv/bin/python3" ]; then
    echo "[-] Python venv bulunamadı: $PROJECT_DIR/venv/bin/python3"
    exit 1
fi

echo "[*] Proje dizini algılandı: $PROJECT_DIR"
mkdir -p /var/log/insider_defense
rm -f "$SOCK"

# Export lightweight zero-PyTorch edge model bundle (~231 KB) ONLY if missing or PyTorch is installed
EDGE_NPZ="$PROJECT_DIR/checkpoints/edge_models.npz"
LSTM_PT="$PROJECT_DIR/checkpoints/lstm_anomaly_model.pt"
if [ ! -f "$EDGE_NPZ" ]; then
    echo "[*] Edge NumPy model paketi dışa aktarılıyor (sıfır PyTorch bellek yükü)..."
    "$PROJECT_DIR/venv/bin/python3" "$PROJECT_DIR/scripts/export_edge_models.py"
elif [ -f "$LSTM_PT" ] && [ "$LSTM_PT" -nt "$EDGE_NPZ" ] && "$PROJECT_DIR/venv/bin/python3" -c "import torch" 2>/dev/null; then
    echo "[*] Güncel PyTorch modeli algılandı, Edge NumPy paketi yenileniyor..."
    "$PROJECT_DIR/venv/bin/python3" "$PROJECT_DIR/scripts/export_edge_models.py"
fi

# Render portable unit file with detected repository path
sed "s|/opt/insider_defense|$PROJECT_DIR|g" "$TEMPLATE" > "$TARGET"
chmod 644 "$TARGET"

echo "[*] systemd servisi yükleniyor ve başlatılıyor (CPUQuota=5%)..."
systemctl daemon-reload
systemctl enable insider-defense.service
systemctl restart insider-defense.service

echo "[*] PyTorch + PPO modelleri %5 CPU kotası altında yükleniyor (lütfen soket açılana kadar bekleyin)..."
READY=0
for i in $(seq 1 120); do
    if [ -S "$SOCK" ]; then
        echo "[+] Soket hazır! ($SOCK — ${i} saniyede ayağa kalktı)"
        READY=1
        break
    fi
    sleep 1
done

if [ "$READY" -eq 0 ]; then
    echo "[!] Uyarı: 120 saniyede soket oluşmadı, son loglar aşağıdadır:"
fi

echo ""
echo "=== SERVİS DURUMU (systemctl status) ==="
systemctl status insider-defense.service --no-pager -l || true

echo ""
echo "=== KAYNAK KOTALARI (CPUQuota & Memory) ==="
systemctl show insider-defense.service -p CPUQuotaPerSecUSec -p MemoryCurrent -p MemoryHigh -p MemoryMax -p ActiveState -p MainPID

echo ""
echo "=== SON LOGLAR (journalctl) ==="
journalctl -u insider-defense.service -n 20 --no-pager
