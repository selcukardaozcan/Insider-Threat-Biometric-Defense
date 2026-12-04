#!/usr/bin/env bash
# Lightweight Wazuh SIEM Manager + Linux auditd Integration Installer (Ubuntu/Debian)
# Designed for low-RAM servers (~150 MB RAM, no heavy OpenSearch/Java stack).
# Installs:
#   1. Kernel-level auditd rules (/etc/audit/rules.d/insider_defense.rules)
#   2. Official Wazuh Manager 4.x APT package (wazuh-analysisd + wazuh-logcollector + wazuh-logtest)
#   3. Custom Insider Defense rules (IDs 100200-100203, MITRE ATT&CK T1078 / T1021.004)
#   4. Live JSON ingestion from /var/log/insider_defense/alerts.json

set -euo pipefail

if [ "$EUID" -ne 0 ]; then
    echo "[-] Lütfen sudo ile çalıştırın: sudo bash scripts/install_wazuh_siem.sh"
    exit 1
fi

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "=== 1. LINUX AUDITD ÇEKİRDEK KURALLARI YÜKLENİYOR ==="
cp "$PROJECT_DIR/config/auditd_insider_defense.rules" /etc/audit/rules.d/insider_defense.rules
chmod 640 /etc/audit/rules.d/insider_defense.rules
augenrules --load || systemctl restart auditd
echo "[+] Aktif insider_defense auditd kuralları:"
auditctl -l | grep insider_defense || true

echo ""
echo "=== 2. WAZUH MANAGER 4.x KURULUMU ==="
if ! dpkg -s wazuh-manager >/dev/null 2>&1; then
    apt-get update -qq
    apt-get install -y gnupg apt-transport-https curl
    curl -s https://packages.wazuh.com/key/GPG-KEY-WAZUH | gpg --batch --yes --no-default-keyring --keyring gnupg-ring:/usr/share/keyrings/wazuh.gpg --import
    chmod 644 /usr/share/keyrings/wazuh.gpg
    echo "deb [signed-by=/usr/share/keyrings/wazuh.gpg] https://packages.wazuh.com/4.x/apt/ stable main" > /etc/apt/sources.list.d/wazuh.list
    apt-get update -qq
    apt-get install -y wazuh-manager
else
    echo "[*] wazuh-manager zaten kurulu."
fi

echo ""
echo "=== 3. ÖZEL KURALLAR (100200-100203) VE JSON LOG KAYNAĞI ENTEGRASYONU ==="
mkdir -p /var/log/insider_defense
touch /var/log/insider_defense/alerts.json
chmod 644 /var/log/insider_defense/alerts.json

cp "$PROJECT_DIR/config/wazuh_rule_sample.xml" /var/ossec/etc/rules/insider_defense_rules.xml
chown root:wazuh /var/ossec/etc/rules/insider_defense_rules.xml
chmod 640 /var/ossec/etc/rules/insider_defense_rules.xml

OSSEC_CONF="/var/ossec/etc/ossec.conf"
# Disable heavy Vulnerability Detection CVE database (prevents ~14 GB disk usage on lightweight servers)
python3 -c '
import re
p = "/var/ossec/etc/ossec.conf"
txt = open(p, encoding="utf-8").read()
txt_new = re.sub(
    r"(<vulnerability-detection>\s*<enabled>)yes(</enabled>)",
    r"\1no\2",
    txt,
    flags=re.DOTALL,
)
if txt_new != txt:
    open(p, "w", encoding="utf-8").write(txt_new)
    print("[+] Wazuh vulnerability-detection (14 GB CVE DB) devre dışı bırakıldı.")
'
if ! grep -q "/var/log/insider_defense/alerts.json" "$OSSEC_CONF"; then
    python3 -c '
p = "/var/ossec/etc/ossec.conf"
txt = open(p, encoding="utf-8").read()
block = """
  <!-- Autonomous Insider Threat Biometric Defense JSON Telemetry -->
  <localfile>
    <log_format>json</log_format>
    <location>/var/log/insider_defense/alerts.json</location>
  </localfile>
</ossec_config>"""
idx = txt.rfind("</ossec_config>")
if idx != -1:
    txt = txt[:idx] + block + txt[idx + len("</ossec_config>"):]
    open(p, "w", encoding="utf-8").write(txt)
    print("[+] /var/ossec/etc/ossec.conf içine JSON localfile bloğu eklendi.")
'
else
    echo "[*] /var/ossec/etc/ossec.conf zaten /var/log/insider_defense/alerts.json dosyasını izliyor."
fi

echo ""
echo "=== 4. WAZUH MANAGER BAŞLATILIYOR ==="
systemctl daemon-reload
systemctl enable wazuh-manager
systemctl restart wazuh-manager
sleep 3
systemctl status wazuh-manager --no-pager | head -n 12

echo ""
echo "=== 5. WAZUH-LOGTEST İLE 100200-100203 KURAL DOĞRULAMASI ==="
printf '%s\n%s\n%s\n%s\n' \
  '{"timestamp":"2026-12-04T13:15:00+0300","component":"insider_defense","defense_event":"keystroke_analysis","user":"ardaozcan","session_id":"sess_ardaozcan_9001","src_ip":"10.0.2.2","risk_score":0.05,"action_taken":"ALLOW","latency_ms":4.2}' \
  '{"timestamp":"2026-12-04T13:15:01+0300","component":"insider_defense","defense_event":"anomaly_detected","user":"ardaozcan","session_id":"sess_ardaozcan_9001","src_ip":"10.0.2.2","risk_score":0.78,"action_taken":"RATE_LIMIT","latency_ms":5.1}' \
  '{"timestamp":"2026-12-04T13:15:02+0300","component":"insider_defense","defense_event":"anomaly_detected","user":"ardaozcan","session_id":"sess_ardaozcan_9001","src_ip":"10.0.2.2","risk_score":0.95,"action_taken":"TERMINATE_SESSION","latency_ms":6.3}' \
  '{"timestamp":"2026-12-04T13:15:03+0300","component":"insider_defense","defense_event":"anomaly_detected","user":"ardaozcan","session_id":"sess_ardaozcan_9001","src_ip":"10.0.2.2","risk_score":0.99,"action_taken":"ISOLATE_IP","latency_ms":12.4}' \
  | /var/ossec/bin/wazuh-logtest 2>&1 | grep -E "Phase 3|id:|level:|description:|mitre\." || true

echo ""
echo "[+] Kurulum ve doğrulama tamamlandı!"
echo "[*] Canlı Wazuh SIEM alarmlarını görmek için:"
echo "    sudo tail -f /var/ossec/logs/alerts/alerts.json | grep --line-buffered insider_defense"
