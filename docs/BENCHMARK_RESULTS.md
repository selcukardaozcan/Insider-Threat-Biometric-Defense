# 📊 WP6 Performans Testleri ve Tez Bulguları (Otomatik Benchmark Raporu)

Bu rapor, Ubuntu 24.04 canlı sunucu ortamında `scripts/generate_thesis_benchmarks.py` tarafından gerçek model ağırlıkları, kişisel biyometri profili, `systemd` cgroups ölçümleri ve canlı SSH logları (`/var/log/insider_defense/alerts.json`) kullanılarak otomatik üretilmiştir.

---

## 1. LSTM Biyometrik Anomali Tespiti Bulguları (Tablo 4.1)

| Metrik | Ölçülen Değer | Açıklama |
| :--- | :---: | :--- |
| Değerlendirilen Örnek Sayısı ($n$) | **1200** | Dengeli Yetkili (`Class 0`) + İç Tehdit (`Class 1`) |
| **ROC-AUC** | **0.9898** | Yüksek ayırt edicilik |
| **EER (Equal Error Rate)** | **%6.08** | Eşik değeri = `0.50` |
| **Doğruluk (Accuracy)** | **%93.75** | Genel doğru sınıflandırma |
| **Kesinlik (Precision)** | **%93.82** | Saldırı tahminlerinin doğruluğu |
| **Duyarlılık (Recall / TPR)** | **%93.67** | Gerçek iç tehditleri yakalama oranı |
| **F1-Skoru** | **%93.74** | Kesinlik ve duyarlılık harmonik ortalaması |
| **Yanlış Pozitif Oranı (FPR)** | **%6.17** | Meşru kullanıcı yanlış alarm oranı |
| Karmaşıklık Matrisi | `TN=563, FP=37, FN=38, TP=562` | `0.50` karar eşiği |

* **Şekil 4.1:** `docs/benchmarks/fig1_roc_curve.png` — PyTorch LSTM Davranışsal Biyometri ROC Eğrisi ve EER Analizi
* **Şekil 4.2:** `docs/benchmarks/fig2_confusion_matrix.png` — Karmaşıklık Matrisi ve Sınıflandırma Performans Metrikleri

---

## 2. PPO Otonom Karar Motoru Karşılaştırması (Tablo 4.2 — 200 Bölüm)

| Savunma Politikası | Ortalama Bölüm Ödülü | Saldırı Engelleme Oranı | Meşru Kullanıcı Yanlış Kesinti |
| :--- | :---: | :---: | :---: |
| **Önerilen PPO + Güvenlik Katmanı** | **+162.12** | **%100.0** | **%0.0** |
| Statik Eşik (`Risk >= 0.70`) | `+153.20` | — | `%0.0` |
| Rastgele Ajan (Baseline) | `-40.17` | — | — |

* **Şekil 4.3:** `docs/benchmarks/fig3_ppo_evaluation.png` — PPO Otonom Savunma Politikası Değerlendirmesi ve Eylem Dağılımı

---

## 3. Gerçek Zamanlı Gecikme (`< 500 ms` SLA) ve Edge Kaynak Optimizasyonu (Tablo 4.3)

| Performans / NFR Metriği | Ölçülen Değer | Hedef (NFR) | Durum |
| :--- | :---: | :---: | :---: |
| Edge NumPy Çıkarım Ortalaması (500 tekrar) | **3.50 ms** (P95: `5.59 ms`) | `< 30 ms` | ✅ |
| Canlı Ubuntu SSH Müdahale Medyanı (`n=355`) | **47.05 ms** (P95: `301.10 ms`, Maks: `498.17 ms`) | `< 500 ms` | ✅ |
| Tepe Bellek Kullanımı (Zero-PyTorch Edge) | **24.9 MB** *(Önceki PyTorch+SB3: 1020.1 MB — %97.6 tasarruf)* | `< 512 MB` | ✅ |
| `systemd` CPU Kotası (`CPUQuotaPerSecUSec`) | **50 ms/s (%5.0)** | `<= %5.0` | ✅ |
| `CPUQuota=5%` Altında Servis Başlatma | **17 sn** *(Önceki: ~516 sn — 30x hızlı)* | Hızlı başlatma | ✅ |
| PyTorch ↔ Edge NumPy Sayısal Eşitlik | **2.24 × 10⁻⁸** maks. mutlak fark | `< 10⁻⁵` | ✅ |

* **Şekil 4.4:** `docs/benchmarks/fig4_live_latency_sla.png` — Model Çıkarım ve Canlı SSH Müdahale Gecikme Dağılımları (`< 500 ms` SLA)
* **Şekil 4.5:** `docs/benchmarks/fig5_edge_optimization.png` — Zero-PyTorch Edge Runtime Bellek ve Açılış Optimizasyonu
* **Şekil 4.6:** `docs/benchmarks/fig6_live_session_timeline.png` — Canlı SSH Oturumu (`sess_ardaozcan_85452`, `60` adım) Risk ve 5 Aşamalı Eskalasyon Zaman Grafiği
