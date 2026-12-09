#!/usr/bin/env bash
# ==============================================================================
# Autonomous Insider Threat Biometric Defense — Universal One-Line Installer
# ==============================================================================
# Remote VPS One-Line Install:
#   curl -fsSL https://raw.githubusercontent.com/selcukardaozcan/Insider-Threat-Biometric-Defense/main/install.sh | sudo bash
#
# Local Existing Clone Install:
#   sudo bash install.sh --local
#
# Options:
#   --local          Install in-place from the current git directory (no clone)
#   --with-training  Also install PyTorch + scikit-learn + pytest (for `enroll` / training)
#   --with-siem      Also install lightweight Wazuh Manager 4.x SIEM
# ==============================================================================

set -euo pipefail

if [ "$EUID" -ne 0 ]; then
    echo "[-] Lütfen root/sudo ile çalıştırın."
    exit 1
fi

REPO_URL="${REPO_URL:-https://github.com/selcukardaozcan/Insider-Threat-Biometric-Defense.git}"
INSTALL_DIR="/opt/insider-defense"
LOCAL_MODE=0
WITH_TRAINING=0
WITH_SIEM=0

for arg in "$@"; do
    case "$arg" in
        --local) LOCAL_MODE=1 ;;
        --with-training) WITH_TRAINING=1 ;;
        --with-siem) WITH_SIEM=1 ;;
    esac
done

echo "==================================================================="
echo "  AUTONOMOUS INSIDER THREAT BIOMETRIC DEFENSE — KURULUM"
echo "==================================================================="

echo "[1/6] Sistem paketleri kontrol ediliyor (gcc, make, python3, iptables, auditd)..."
MISSING_PKGS=0
for bin_cmd in gcc make python3 iptables auditctl git curl; do
    if ! command -v "$bin_cmd" >/dev/null 2>&1; then
        MISSING_PKGS=1
        break
    fi
done
if [ "$MISSING_PKGS" -eq 1 ]; then
    apt-get update -qq -o Acquire::CompressionTypes::Order::=gz || apt-get update -qq || true
    apt-get install -y -qq build-essential gcc make python3 python3-venv python3-pip iptables auditd git curl
else
    echo "    [+] Tüm gerekli sistem paketleri zaten kurulu (apt atlandı)."
fi

if [ "$LOCAL_MODE" -eq 1 ]; then
    INSTALL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    echo "[2/6] Yerel kurulum modu: $INSTALL_DIR"
else
    echo "[2/6] Depo indiriliyor/güncelleniyor: $REPO_URL -> $INSTALL_DIR"
    if [ -d "$INSTALL_DIR/.git" ]; then
        git -C "$INSTALL_DIR" pull --ff-only origin main || true
    else
        rm -rf "$INSTALL_DIR"
        git clone "$REPO_URL" "$INSTALL_DIR"
    fi
fi

echo "[3/6] Python sanal ortamı hazırlanıyor..."
if [ ! -d "$INSTALL_DIR/venv" ]; then
    python3 -m venv "$INSTALL_DIR/venv"
fi
"$INSTALL_DIR/venv/bin/pip" install --quiet --upgrade pip
"$INSTALL_DIR/venv/bin/pip" install --quiet numpy pyyaml fastapi uvicorn httpx

if [ "$WITH_TRAINING" -eq 1 ]; then
    echo "    [*] Eğitim/kayıt paketleri kuruluyor (torch CPU, scikit-learn, pytest)..."
    "$INSTALL_DIR/venv/bin/pip" install --quiet --index-url https://download.pytorch.org/whl/cpu torch
    "$INSTALL_DIR/venv/bin/pip" install --quiet scikit-learn pandas matplotlib pytest gymnasium stable-baselines3
fi

echo "[4/6] Şeffaf forkpty() C sensörü derleniyor ve tüm kullanıcılar için kuruluyor..."
make -C "$INSTALL_DIR/src/sensor" clean all
mkdir -p /usr/local/libexec/insider-defense
cp "$INSTALL_DIR/src/sensor/keystroke_collector" /usr/local/libexec/insider-defense/keystroke_collector
chmod 755 /usr/local/libexec/insider-defense/keystroke_collector

cp "$INSTALL_DIR/scripts/insider_defense_hook.sh" /etc/profile.d/insider_defense_hook.sh
chmod 644 /etc/profile.d/insider_defense_hook.sh

echo "[5/6] Çekirdek auditd kuralları ve global 'insider-defense' CLI kuruluyor..."
if [ -f "$INSTALL_DIR/config/auditd_insider_defense.rules" ]; then
    cp "$INSTALL_DIR/config/auditd_insider_defense.rules" /etc/audit/rules.d/insider_defense.rules
    chmod 640 /etc/audit/rules.d/insider_defense.rules
    augenrules --load >/dev/null 2>&1 || systemctl restart auditd || true
fi

# Make checkpoints/profiles & data sticky-writable (1777) so non-sudo VPS testers can enroll
# their own profiles without being able to overwrite/delete other users' files
mkdir -p "$INSTALL_DIR/checkpoints/profiles" "$INSTALL_DIR/data" /var/log/insider_defense
chmod 1777 "$INSTALL_DIR/checkpoints/profiles" "$INSTALL_DIR/data"

cat << EOF > /usr/local/bin/insider-defense
#!/usr/bin/env bash
export PYTHONPATH="$INSTALL_DIR:\${PYTHONPATH:-}"
exec "$INSTALL_DIR/venv/bin/python3" -m src.cli.main "\$@"
EOF
chmod 755 /usr/local/bin/insider-defense

echo "[6/6] 7/24 systemd savunma servisi (CPUQuota=5%, <512MB RAM) başlatılıyor..."
bash "$INSTALL_DIR/scripts/install_systemd.sh"

if [ "$WITH_SIEM" -eq 1 ]; then
    bash "$INSTALL_DIR/scripts/install_wazuh_siem.sh"
fi

echo ""
echo "==================================================================="
echo "  [+] KURULUM TAMAMLANDI! Artık her yerden kullanabilirsiniz:"
echo "      sudo insider-defense status"
echo "      sudo insider-defense ui                  (Canlı SOC Web Paneli :8443)"
echo "      sudo insider-defense whitelist <SIZIN_IP_ADRESINIZ>"
echo "      sudo insider-defense add-tester ali"
echo "      insider-defense enroll --user ardaozcan"
echo "      sudo insider-defense unblock --all"
echo "==================================================================="
