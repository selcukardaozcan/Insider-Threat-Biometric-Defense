# Proje Son Kaldığımız Yer (Checkpoint — 14 Aralık 2026)

## Tamamlananlar (Yerel VM & Uygulama %100 Doğrulandı!)
- **WP1–WP5 & WP6 Benchmarklar:** %100 tamamlandı (`12–17 MB` RAM, `CPUQuota=5%`, `4.11 ms` Edge çıkarım, `0.9898` kişisel ROC-AUC, `0.9972` çoklu insan çapraz ROC-AUC, `0.9839` 51-insanlı CMU LSTM ROC-AUC, canlı Wazuh 4.14.11 Rules `100200–100203`, 7 `auditd` kuralı).
- **3. Ödev PDF'i (Final Teslimi — Son Teslim: 11 Ocak 2027, 23:59):** `docs/selçuk_arda_özcan_ödev_3.pdf` (16 sayfa, 6 UML 2.5 vektör SVG + 6 SOC ekranı + canlı doğrulama, yerel/git dışı) hazır.
- **Faz 1 + Faz 2 + Canlı Stres & Tarayıcı Denetimi:**
  - Gerçek 5 aşamalı savunma (`ALLOW`, native `syslog` + ertelenmiş `auditctl`, `SIGUSR1`/`SIGUSR2` 250ms TTY tarpit, PID-reuse korumalı cerrahi `SIGKILL`, çekirdek senkronlu `iptables DROP` + TTL + `whitelist_ips`).
  - Canlı 6 ekranlı **SENTINEL-AI SOC Web Konsolu** (`src/web/`, 7/24 `sudo insider-defense ui --daemon`, RBAC `admin`/`analyst`, 0-tuş `/proc` canlı SSH keşfi, tek tıkla `Kes (SIGKILL)`, `203.0.113.55` gerçek `iptables` blok/unblock, canlı `config.yaml` hot-reload, **53/53 HTTP 200 & 0 JS hatası**).
  - Gerçek çoklu kullanıcı canlı kanıtı: `ardaozcan` (`311.4 ms`) + `test_arkadas` (`844.7 ms`, `ROC-AUC 0.9972`), sıfır restart hot-reload (`Risk 0.999 -> 0.002`) ve çapraz insan saldırısı canlı yakalama (`Risk 1.000 -> SIGKILL`).
  - **`22 / 22 PASSED`** otomatik `pytest` paketi.
- **Faz 3a:** Profesyonel `README.md` yenilendi ve stabil sürüm resmi açık depoya (`Insider-Threat-Biometric-Defense`) eşitlendi.

## Sıradaki 2 Adım (Unutulmayacaklar)
1. **Faz 3b — Bulut VPS Kurulumu & Arkadaşlarla Gerçek WAN SSH Çoklu Kullanıcı Testi:**
   - Temiz Ubuntu VPS'e tek satır `curl -fsSL https://raw.githubusercontent.com/selcukardaozcan/Insider-Threat-Biometric-Defense/main/install.sh | sudo bash -s -- --with-training` ile kurulum,
   - `sudo insider-defense whitelist <SENIN_IP>`, `sudo insider-defense ui --daemon`, `sudo insider-defense ui --set-password admin`,
   - `sudo insider-defense add-tester <arkadas1..3>`, 1'er dakikalık `enroll`, `retrain-all`, ardından gerçek WAN SSH insan-vs-insan saldırı saha verisi toplama.
2. **Final — BAİBÜ Lisans Bitirme Tezi (`.docx`):**
   - BAİBÜ tez yazım kılavuzuna (Times New Roman 12pt, 1.5 aralık, sol 4cm / üst 3cm / sağ-alt 2.5cm, `[1]` ardışık kaynakça, Tablo üstte / Şekil altta) birebir uygun nihai bitirme tezi.
