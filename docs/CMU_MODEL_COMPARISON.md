# 🔬 CMU 51 Gerçek İnsan Veri Seti: LSTM vs. Klasik ML Kıyaslaması (Tablo 4.4)

Bu deney, **Killourhy & Maxion (2009)** CMU Keystroke Dynamics Benchmark veri setindeki **51 gerçek kullanıcı (20.400 örnek)** üzerinden rastgele seçilen **10 hedef kullanıcıya** (her biri diğer 50 gerçek kullanıcıya karşı) uygulanmıştır.

| Model | Ortalama ROC-AUC | Ortalama EER (%) | Ortalama Doğruluk (%) | Ortalama F1 (%) |
| :--- | :---: | :---: | :---: | :---: |
| **PyTorch LSTM (Önerilen)** | **0.9839 ± 0.0099** | **%5.10** | **%94.65** | **%94.64** |
| Random Forest | 0.9944 ± 0.0074 | %2.90 | %96.95 | %96.93 |
| k-NN (k=5) | 0.9736 ± 0.0182 | %5.65 | %92.25 | %91.42 |
| One-Class SVM | 0.9117 ± 0.0551 | %14.45 | %85.20 | %85.36 |
| Isolation Forest | 0.9086 ± 0.0666 | %15.75 | %80.25 | %76.79 |

* **Şekil 4.7:** `docs/benchmarks/fig7_cmu_model_comparison.png` — 51 Gerçek İnsanlı CMU Veri Setinde LSTM ve Klasik ML Modellerinin ROC-AUC ve EER Karşılaştırması.
* **Toplam Deney Süresi:** `98.6 sn`.

### Akademik Değerlendirme (Neden Canlı SSH Ortamında LSTM?)
- Sabit 10 karakterlik parolada (`.tie5Roanl`) her özellik sütunu sabit bir karakter pozisyonuna karşılık geldiği için tablosal `Random Forest` ve `k-NN` yüksek başarı gösterebilmektedir.
- Ancak canlı **serbest metin (free-text) SSH komut akışında** komut uzunlukları ve karakter dizilimleri sürekli değiştiğinden sabit sütunlu tablosal modeller doğrudan uygulanamaz; **PyTorch LSTM** ise değişken uzunluklu kayar pencere zaman serilerinde hem yüksek ROC-AUC hem de `Edge NumPy` ile **`~4 ms`** gerçek zamanlı çıkarım sunmaktadır.
