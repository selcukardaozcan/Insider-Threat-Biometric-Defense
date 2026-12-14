# 🛡️ Autonomous Insider Threat Biometric Defense System (SENTINEL-AI)

> **Sunucu Güvenliğinde İç Tehditlerin (MITRE ATT&CK T1078) Davranışsal Biyometri ve Pekiştirmeli Öğrenme ile Gerçek Zamanlı Tespiti ve Otonom Müdahale Mimarisi**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![C POSIX PTY](https://img.shields.io/badge/Sensor-C%20forkpty()%20%7C%200%20Warnings-00599C.svg)](src/sensor/keystroke_collector.c)
[![Zero-PyTorch Edge](https://img.shields.io/badge/Edge%20Runtime-NumPy%2016.5MB%20RAM-10B981.svg)](src/models/edge_runtime.py)
[![Wazuh SIEM 4.14](https://img.shields.io/badge/SIEM-Wazuh%204.14%20%2B%20auditd-00A4E4.svg)](config/wazuh_rule_sample.xml)
[![FastAPI SOC](https://img.shields.io/badge/Web%20SOC-FastAPI%20%2B%20SSE%20%2B%20RBAC-0284C7.svg)](src/web/app.py)
[![Tests](https://img.shields.io/badge/Pytest-22%2F22%20PASSED-22C55E.svg)](tests/)
[![License: MIT](https://img.shields.io/badge/License-MIT-F59E0B.svg)](LICENSE)

---

## 📌 Proje Özeti

Bu proje, Linux sunucularına çalınmış geçerli kimlik bilgileriyle (**Insider Threat — MITRE ATT&CK T1078**) yapılan ve geleneksel imza/kural tabanlı güvenlik duvarları tarafından yakalanamayan SSH sızmalarını gerçek zamanlı olarak tespit edip otonom biçimde durduran uç nokta siber savunma sistemidir.

- **Şeffaf C `forkpty()` Sensörü:** Tüm etkileşimli SSH oturumlarını gerçek `/bin/bash` deneyimini bozmadan (ve `scp`/`sftp`/tek komutlu SSH'ı etkilemeden) sarar; milisaniye hassasiyetinde (`CLOCK_MONOTONIC`) tuş geçiş sürelerini (*flight time*) toplar, parola istemlerinde (`ECHO=0`) tuş kodunu maskeler.
- **Zero-PyTorch Edge NumPy Motoru:** Eğitimde **PyTorch 2-katmanlı LSTM** + **Stable-Baselines3 PPO** kullanır; üretimde ağırlıklar `231.5 KB` `.npz` paketine aktarılarak (PyTorch bit-eşitliği `2.24e-8` / `0.00e+00`) 7/24 `systemd` servisi **`12–17 MB RAM`** ve zorunlu **`CPUQuota=5%`** altında çalışır.
- **Çok Kullanıcılı Sıcak Yükleme (Hot-Reload):** Her Linux kullanıcısı (`checkpoints/profiles/<user>.npz`) kendi 1 dakikalık yazım profiliyle korunur; kayıtsız kullanıcılar `unenrolled_policy: monitor` sayesinde kayıt (`enroll`) sırasında kesilmez, kayıt bittiği saniye servis yeniden başlamadan otonom korumaya geçer.
- **Gerçek 5 Aşamalı Otonom Müdahale:**
  1. `0: ALLOW` — Kesintisiz akış (`SIGUSR2` ile önceki yavaşlatmayı temizler)
  2. `1: AUDIT_INCREASE` — Yerel POSIX `syslog` + dinamik çekirdek `auditctl` (`execve`) kuralı
  3. `2: RATE_LIMIT` — Hedef sensör PID'sine `SIGUSR1` → **250 ms/tuş fiziksel TTY tarpit**
  4. `3: TERMINATE_SESSION` — `streak >= 3` şartıyla cerrahi PID `SIGKILL` (aynı IP'deki kardeş SSH oturumları korunur, Linux PID-reuse korumalı)
  5. `4: ISOLATE_IP` — Tekrarlı ihlalde çekirdek senkronlu `iptables INSIDER_DEFENSE DROP` + yönetici `whitelist_ips` koruması + otomatik TTL açma
- **Canlı 6 Ekranlı SENTINEL-AI SOC Web Konsolu (`insider-defense ui`):** Sıfır Node.js, FastAPI + SSE canlı akış, PBKDF2/HttpOnly RBAC (`admin` tam yetkili / `analyst` salt-okunur), 0-tuş `/proc` canlı SSH oturum keşfi, tek tıkla manuel `SIGKILL`, gerçek `iptables` karantina/whitelist yönetimi ve canlı `config.yaml` eşik hot-reload.

---

## 📊 Doğrulanmış Performans & Benchmark Sonuçları (Ubuntu 24.04)

| Metrik | Hedeflenen Kısıt (NFR) | Gerçek Canlı Ölçüm |
|---|---|---|
| **Kişisel / Çapraz İnsan ROC-AUC** | Yüksek ayrım gücü | **0.9898** (Kişisel) • **0.9972** (Çoklu İnsan) • **0.9839** (51 İnsanlı CMU LSTM) |
| **Çıkarım & Müdahale Süresi (SLA)** | `< 500 ms` | Edge çıkarım **4.11 ms** • Canlı SSH medyan **47.05 ms** • Wazuh 100203 **4.94 ms** |
| **Sunucu RAM Tüketimi** | `< 512 MB` | **12.0 – 17.1 MB** (`1020.1 MB` PyTorch'tan **%98 tasarruf**) |
| **Arka Plan CPU Kotası** | `<= %5` | `systemd cgroups v2` zorunlu **`CPUQuota=5%` (`50 ms/s`)** |
| **Wazuh SIEM & Çekirdek Denetim** | MITRE ATT&CK Korelasyon | Canlı **Wazuh 4.14.11** (Rules `100200–100203`, `T1078`/`T1021.004`) + 7 `auditd` kuralı |
| **Otomatik Regresyon Testleri** | Birim & Güvenlik | **`22 / 22 PASSED`** (`insider-defense test`) |

<p align="center">
  <img src="docs/benchmarks/fig7_cmu_model_comparison.png" width="49%" alt="51 Gerçek İnsanlı CMU Kıyaslaması"/>
  <img src="docs/benchmarks/fig5_edge_optimization.png" width="49%" alt="Zero-PyTorch Edge RAM ve Açılış Optimizasyonu"/>
</p>

> Tüm 7 yüksek çözünürlüklü (300 DPI) benchmark grafiği: [`docs/benchmarks/`](docs/benchmarks/) • Detaylı raporlar: [`docs/BENCHMARK_RESULTS.md`](docs/BENCHMARK_RESULTS.md), [`docs/CMU_MODEL_COMPARISON.md`](docs/CMU_MODEL_COMPARISON.md)

---

## 🚀 Tek Satırda Kurulum (Ubuntu 22.04 / 24.04 & Debian VPS)

```bash
# Hafif 7/24 Zero-PyTorch Edge kurulumu (< 20 MB RAM + Canlı Web SOC Paneli)
curl -fsSL https://raw.githubusercontent.com/selcukardaozcan/Insider-Threat-Biometric-Defense/main/install.sh | sudo bash

# Çok kullanıcılı profil eğitimi (`enroll`) ve pytest dahil tam kurulum:
curl -fsSL https://raw.githubusercontent.com/selcukardaozcan/Insider-Threat-Biometric-Defense/main/install.sh | sudo bash -s -- --with-training
```

Yerel klon üzerinden kurulum için:
```bash
git clone https://github.com/selcukardaozcan/Insider-Threat-Biometric-Defense.git
cd Insider-Threat-Biometric-Defense
sudo bash install.sh --local
```

---

## 💻 Global `insider-defense` CLI Komutları

| Komut | Açıklama |
|---|---|
| `sudo insider-defense status` | Servis durumu, RAM/CPU kotası, `auditd`/`wazuh`/`web-ui`, profiller, beyaz liste ve son olaylar |
| `sudo insider-defense whitelist <IP>` | Yönetici / Tailscale IP'sini beyaz listeye ekler (hot-reload, kendini kilitleme koruması) |
| `sudo insider-defense add-tester <isim>` | Çok kullanıcılı VPS testleri için kısıtlı (sudo'suz) Linux SSH hesabı açar |
| `insider-defense enroll --user <isim>` | 1 dakikalık kişisel tuş ritmi kaydı + gerçek çapraz insan eğitimi + `.npz` hot-reload |
| `insider-defense retrain-all` | Tüm kayıtlı kullanıcıları `data/enrollment_*.json` üzerinden karşılıklı yeniden eğitir |
| `sudo insider-defense mode <autonomous\|monitor>` | Savunma modunu servis kesmeden 2 saniyede canlı değiştirir |
| `sudo insider-defense unblock [<IP> \| --all]` | `INSIDER_DEFENSE` `iptables` zincirinden IP engelini kaldırır |
| `sudo insider-defense ui [--daemon \| --stop]` | Canlı SENTINEL-AI SOC Web Konsolunu (`127.0.0.1:8443`) başlatır / 7/24 servise alır |
| `sudo insider-defense ui --set-password admin` | Web paneli RBAC kullanıcı parolasını günceller |
| `sudo insider-defense siem` | Hafif Wazuh Manager 4.x SIEM + özel `100200–100203` kurallarını kurar |
| `insider-defense test` | 22 otomatik güvenlik, çekirdek ve Web RBAC `pytest` testini çalıştırır |

### Canlı SOC Web Panelini Güvenli Açma (SSH Tüneli)
```bash
# Sunucuda (7/24 arka plan servisi olarak):
sudo insider-defense ui --daemon

# Kendi bilgisayarınızda (kabuksuz güvenli tünel):
ssh -N -L 8443:127.0.0.1:8443 <kullanici>@<sunucu-ip>
# Tarayıcıda açın: http://127.0.0.1:8443
```
- **Varsayılan Roller:** `admin` / `sentinel-admin` (*Güvenlik Mühendisi — tam yetki*) • `analyst` / `sentinel-analyst` (*SOC Analisti — salt-okunur*). Üretimde `sudo insider-defense ui --set-password admin` ile parolayı mutlaka değiştirin.

---

## 🏗️ Mimari & UML 2.5 Diyagramları

Projenin tüm 6 standart UML 2.5 vektör diyagramı [`docs/uml/`](docs/uml/) dizinindedir:
- [`uml1_use_case.svg`](docs/uml/uml1_use_case.svg) — Kullanım Senaryosu (Use Case)
- [`uml2_component.svg`](docs/uml/uml2_component.svg) — *System-of-Systems* Bileşen (Component)
- [`uml3_class.svg`](docs/uml/uml3_class.svg) — Gerçek `src/` Kod Tabanı Sınıf (Class)
- [`uml4_sequence.svg`](docs/uml/uml4_sequence.svg) — `<500 ms` SLA Sıralama (Sequence)
- [`uml5_state_machine.svg`](docs/uml/uml5_state_machine.svg) — 5 Aşamalı Eskalasyon Durum Makinesi (State Machine)
- [`uml6_deployment.svg`](docs/uml/uml6_deployment.svg) — Üretim & Bulut VPS Dağıtım (Deployment)

```
Insider-Threat-Biometric-Defense/
├── install.sh                         # Tek satır evrensel Ubuntu/Debian kurucu
├── config/
│   ├── config.yaml                    # Canlı hot-reload politika, eşikler & whitelist
│   ├── auditd_insider_defense.rules   # 7 çekirdek auditd kuralı
│   ├── wazuh_rule_sample.xml          # Özel Wazuh 100200–100203 & MITRE kuralları
│   └── systemd/                       # 7/24 daemon (%5 CPU) & web-ui servis şablonları
├── src/
│   ├── sensor/                        # C forkpty() PTY sensörü (SIGUSR1/2 tarpit) & UDP daemon
│   ├── feature_extraction/            # Kayar pencere, düşünme molası tavanı, TTL eviction
│   ├── models/                        # PyTorch LSTM + Zero-PyTorch Edge NumPy çalışma zamanı
│   ├── rl_agent/                      # Gymnasium ortamı + SB3 PPO savunma ajanı
│   ├── defense/                       # Orchestrator, cerrahi SessionManager, iptables FirewallManager
│   ├── logging_siem/                  # Suricata-çakışmasız döngüsel Wazuh JSON günlükleyici
│   ├── web/                           # FastAPI + SSE + RBAC 6 ekranlı canlı SOC Web Konsolu
│   └── cli/                           # Global `insider-defense` yönetim CLI'si
├── scripts/                           # enroll_user.py, export_edge_models.py, benchmark & SIEM kurulum
├── tests/                             # 22 otomatik pytest güvenlik, eşdeğerlik & RBAC testi
└── docs/                              # Mimari, literatür, kaynakça, 6 UML SVG & 7 tez grafiği
```

---

## 🎓 Akademik Künye

- **Geliştirici:** Selçuk Arda Özcan — Bolu Abant İzzet Baysal Üniversitesi (BAİBÜ), Bilgisayar Mühendisliği Bölümü
- **Danışman:** Doç. Dr. İsmail Hakkı Parlak
- **Dokümantasyon:** [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) • [`docs/LITERATURE_REVIEW.md`](docs/LITERATURE_REVIEW.md) • [`docs/REFERENCES.md`](docs/REFERENCES.md)
- **Lisans:** MIT Lisansı
