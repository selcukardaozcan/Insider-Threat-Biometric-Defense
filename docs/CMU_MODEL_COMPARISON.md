# 🔬 CMU 51 Gerçek İnsan Veri Seti: LSTM vs. Klasik ML Kıyaslaması (Tablo 4.4)

Bu deney, **Killourhy & Maxion (2009)** CMU Keystroke Dynamics Benchmark veri setindeki **51 gerçek kullanıcı (20.400 örnek)** üzerinden rastgele seçilen **10 hedef kullanıcıya** (her biri diğer 50 gerçek kullanıcıya karşı) uygulanmıştır.

| Model | Ortalama ROC-AUC | Ortalama EER (%) | Ortalama Doğruluk (%) | Ortalama F1 (%) |
| :--- | :---: | :---: | :---: | :---: |
| **PyTorch LSTM (Önerilen)** | **0.8791 ± 0.1002** | **%17.45** | **%82.20** | **%78.52** |
| Random Forest | 0.9944 ± 0.0074 | %2.90 | %96.95 | %96.93 |
| k-NN (k=5) | 0.9736 ± 0.0182 | %5.65 | %92.25 | %91.42 |
| One-Class SVM | 0.9117 ± 0.0551 | %14.45 | %85.20 | %85.36 |
| Isolation Forest | 0.9086 ± 0.0666 | %15.75 | %80.25 | %76.79 |

* **Şekil 4.7:** `docs/benchmarks/fig7_cmu_model_comparison.png` — 51 Gerçek İnsanlı CMU Veri Setinde LSTM ve Klasik ML Modellerinin ROC-AUC ve EER Karşılaştırması.
* **Toplam Deney Süresi:** `58.7 sn`.
