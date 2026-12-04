# 📖 Literatür Taraması ve Karşılaştırmalı Analiz (Tez Bölüm 2 Taslağı)

Bu doküman, bitirme tezinin **2. Literatür Taraması (Genel Kısımlar)** bölümü için Google Scholar / IEEE Xplore / Springer / arXiv indekslerinden seçilip tam metin PDF'leri doğrudan incelenen **9 akademik çalışmanın** (8 alan çalışması + 1 temel PPO algoritma makalesi) özünü, **PDF'lerden doğrulanmış kesin sayısal bulgularını**, eksiklerini ve **bizim önerdiğimiz otonom siber savunma mimarisinin özgün katkılarını** içerir.

> İndirilen tam metin PDF'ler `docs/papers/` dizininde yerelde saklanmaktadır (`.gitignore` kapsamında GitHub'a gönderilmez).

---

## 1. Ayak: Davranışsal Biyometri (Tuş Vuruşu Dinamikleri)

### Çalışma 1: Killourhy & Maxion (2009) — Klasik Tuş Dinamiği Anomali Tespiti Kıyaslaması
- **Künye (BAİBÜ Formatı):** Killourhy, K. S., Maxion, R. A., “Comparing Anomaly-Detection Algorithms for Keystroke Dynamics”, ***IEEE/IFIP International Conference on Dependable Systems & Networks (DSN)***, IEEE, Lisbon, 125-134, (2009).
- **Doğrulanmış Bağlantılar:** DOI: https://doi.org/10.1109/DSN.2009.5270346 | Veri Seti Aynası (HTTP 200): https://github.com/njanakiev/keystroke-biometrics/blob/master/data/DSL-StrongPasswordData.csv
- **Amaç ve Mantık:** 51 kullanıcıdan sabit 10 karakterlik parola (`.tie5Roanl`) 400'er kez toplanarak (**20.400 örnek**) basılı tutma (*Hold/Dwell*) ve tuşlar arası geçiş (*Flight/DD/UD*) süreleri üzerinde Manhattan, Mahalanobis, k-NN, One-Class SVM ve Neural Network gibi **14 klasik anomali tespit algoritması** karşılaştırılmıştır.
- **Çalışmanın Eksikleri:**
  - Yalnızca **sabit metinli (fixed-text) parola girişi** anında doğrulama yapar; kullanıcı oturum açtıktan sonra sürekli izleme (*continuous authentication*) sunmaz.
  - Derin zaman serisi mimarileri (LSTM) yerine geleneksel istatistiksel/mesafe yöntemlerine dayanır.
  - Anomali tespitinde yalnızca sınıflandırma skoru üretir; **otonom müdahale veya oturum sonlandırma mekanizması yoktur**.
- **Bizim Projemizin Artısı:**
  - Aynı CMU kıyaslama veri seti temel alınarak **PyTorch LSTM** derin öğrenme ağıyla zaman serisi bağımlılıkları modellenmiş ve canlı **SSH terminal oturumu boyunca sürekli izlemeye** geçilmiştir.
  - Tespit sonucunda **Stable-Baselines3 PPO** ajanı ile `< 500 ms` SLA (ölçülen `29.54 ms`) içinde otonom oturum sonlandırma (`SIGKILL`) ve `iptables` IP karantinası uygulanır.

---

### Çalışma 2: Acien, Morales, Monaco, Vera-Rodriguez & Fierrez (2022) — TypeNet
- **Künye (BAİBÜ Formatı):** Acien, A., Morales, A., Monaco, J. V., Vera-Rodriguez, R., Fierrez, J., “TypeNet: Deep Learning Keystroke Biometrics”, ***IEEE Transactions on Biometrics, Behavior, and Identity Science***, 4(1), 57-70, (2022).
- **Doğrulanmış Bağlantılar:** IEEE DOI: https://doi.org/10.1109/TBIOM.2021.3112540 | arXiv PDF (HTTP 200): https://arxiv.org/pdf/2101.05570.pdf
- **Yerel PDF:** `docs/papers/Acien_et_al_2022_TypeNet_Keystroke_Biometrics.pdf`
- **Amaç ve Mantık:** Serbest metin (*free-text*) tuş vuruşlarıyla **internet ölçeğinde** (100.000+ kullanıcı) yeni kullanıcı eklendiğinde yeniden eğitim gerektirmeyen biyometrik doğrulama geliştirmektir. Her tuş için 5 öznitelik (*Hold, Inter-key, Press, Release* ve normalize ASCII tuş kodu) çıkarılarak **2 katmanlı 128 birimli LSTM** (200.458 parametre, BatchNorm, Dropout 0.5, Recurrent Dropout 0.2) ile $1 \times 128$ embedding üretilir. Softmax, Contrastive ve **Triplet Loss** ($\alpha = 1.5$) karşılaştırılmıştır.
- **PDF'ten Doğrulanmış Sayısal Bulgular:**
  - *Aalto Desktop* (168.000 kullanıcı, >136 milyon tuş): Triplet Loss ile en iyi **%1.2 EER** ($M=70, G=10$); standart karşılaştırmada ($M=50, G=5, k=1.000$) **%2.2 EER** (CNN+RNN %13.7, POHMM %24.7, SVM %43.1).
  - *Aalto Mobile* (60.000 kullanıcı, >63 milyon tuş): En iyi **%6.3 EER** ($M=100, G=10$); standart senaryoda **%9.2 EER**.
  - *Genelleme Testleri (yeniden eğitimsiz):* Masaüstü modeli *Buffalo (Free)*'da **%7.6 EER**, kontrolsüz gerçek ortam olan *Clarkson II*'de **%26.8 EER** (tüm veri $G=10, M=150$ ile **%17.2 EER**); çapraz cihazda masaüstü $\to$ mobil **%13.7 EER**, mobil $\to$ masaüstü **%21.4 EER**.
- **Çalışmanın Eksikleri:**
  - Çapraz cihaz ve kontrolsüz ortamlara genellemede hata oranları belirgin biçimde artmaktadır; ayrıca ASCII tuş kodlarının girdi olarak verilmesi metin/dil benzerliğine bağımlılık oluşturmuştur (Levenshtein korelasyonu $p \approx 0.51\text{–}0.53$).
  - Tamamen **çevrimdışı biyometrik doğrulamaya** odaklanır; canlı Linux/SSH sunucu sensörü, işlemci kotası, otonom ağ izolasyonu ve SIEM/SOC entegrasyonu içermez.
- **Bizim Projemizin Artısı:**
  - Düşük seviyeli **C sensörü (`termios` + `clock_gettime`)** ve Unix domain soketi üzerinden canlı SSH oturumlarını `< %5` CPU kotasıyla (`systemd CPUQuota=5%`) gerçek zamanlı izler.
  - Sadece doğrulama skoru üretmekle kalmaz; riski **PPO pekiştirmeli öğrenme ajanı** ile 5 aşamalı otonom müdahaleye ve **Wazuh SIEM (MITRE ATT&CK T1078)** alarmlarına dönüştürür.

---

### Çalışma 3: Li, Chang & Stamp (2022) — Serbest Metin Tuş Dinamiği (KDI / CNN-GRU)
- **Künye (BAİBÜ Formatı):** Li, J., Chang, H.-C., Stamp, M., “Free-Text Keystroke Dynamics for User Authentication”, ***Artificial Intelligence for Cybersecurity***, Springer, (2022) (arXiv:2107.07009).
- **Doğrulanmış Bağlantılar:** DOI: https://doi.org/10.48550/arXiv.2107.07009 | arXiv PDF (HTTP 200): https://arxiv.org/pdf/2107.07009.pdf
- **Yerel PDF:** `docs/papers/Li_et_al_2022_FreeText_Keystroke_Dynamics.pdf`
- **Amaç ve Mantık:** Serbest metin tuş dizilerini ($N=50, 75, 100$) iki farklı gösterime dönüştürerek kullanıcı başına ikili sınıflandırma yapar: (1) En sık kullanılan **42 tuş** için `UD, DD, DU, UU` ve `duration` kanallarından oluşan **$5 \times 42 \times 42$ görüntü benzeri geçiş matrisi (KDI)** + **CNN**, (2) sıralı **KDS** + **CNN-GRU** hibrit ağı. Aşırı öğrenmeyi azaltmak için **Cutout** maskeleme tekniği uygulanmıştır.
- **PDF'ten Doğrulanmış Sayısal Bulgular:**
  - *SUNY Buffalo* (148 kullanıcı, 5-katlı çapraz doğrulama): CNN ($N=75$) **%98.75 Accuracy / 0.0057 EER**; $5 \times 5$ çekirdek ($N=100$) **%98.61 Accuracy / 0.0049 EER**; Cutout ile CNN-GRU one-hot **%98.50 Accuracy / 0.0085 EER**.
  - *Clarkson II* (80 kullanıcı, 2.5 yıllık kontrolsüz veri): CNN ($N=100$, Cutout) **%92.09 Accuracy / 0.0715 EER**; CNN-GRU ($N=50$) **%91.91 Accuracy / 0.0774 EER** (referans Xiaofeng vd.'nin 0.0597 EER değerinin gerisinde kalmıştır).
- **Çalışmanın Eksikleri:**
  - KDI yalnızca en sık 42 tuşu kapsar (SSH terminalindeki özel/sembol tuşlarını dışlar) ve tekrarlayan tuş çiftlerinin ortalamasını aldığı için zamansal sıra bilgisini kaybeder.
  - $5 \times 42 \times 42$ matris dönüşümü ve CNN çıkarımı sunucu arka planında ağır işlem maliyeti doğurur; ayrıca kullanıcının komut yazarken doğal olarak duraksaması (**düşünme molaları**) kaynaklı yanlış pozitifleri önleyen bir mekanizma içermez.
- **Bizim Projemizin Artısı:**
  - Doğrudan hafif **4 öznitelikli 30 adımlık kayar pencere** (`Dwell`, `Flight`, `Velocity`, `Pause`) ile CPU'da `~4 ms` inferans süresi elde edilir.
  - **Düşünme molası toleransı** (`flight > 2000 ms` tavan sınırlaması + `streak >= 3` ardışık doğrulama kuralı) ile meşru sistem yöneticilerinin yanlışlıkla oturumdan atılması engellenir.

---

## 2. Ayak: LSTM ile İç Tehdit Tespiti

### Çalışma 4: Ma & Rastogi (2020) — DANTE (Sistem Logları Üzerinde LSTM)
- **Künye (BAİBÜ Formatı):** Ma, Q., Rastogi, N., “DANTE: Predicting Insider Threat using LSTM on System Logs”, ***IEEE 19th International Conference on Trust, Security and Privacy in Computing and Communications (TrustCom)***, IEEE, Guangzhou, 1151-1156, (2020).
- **Doğrulanmış Bağlantılar:** IEEE DOI: https://doi.org/10.1109/TrustCom50675.2020.00153 | arXiv PDF (HTTP 200): https://arxiv.org/pdf/2102.05600.pdf
- **Yerel PDF:** `docs/papers/Ma_Rastogi_2020_DANTE_Insider_Threat_LSTM.pdf`
- **Amaç ve Mantık:** DeepLog yaklaşımından esinlenerek `http`, `email`, `device`, `logon` ve `file` loglarını kullanıcı bazında günlük (24 saatlik) **log anahtarı dizilerine (workflow)** dönüştürür. Yalnızca normal (benign) kullanıcı verisiyle eğitilen LSTM, son $h$ log anahtarından bir sonrakini tahmin eder; normal davranış tabanından (baseline) sapan iş akışlarını CERT tehdit senaryolarına sınıflandırır.
- **PDF'ten Doğrulanmış Sayısal Bulgular:**
  - *CERT Insider Threat Dataset r5.2* (**2.000 kullanıcı**, **79.856.704 log**; 1.901 benign + 4 farklı saldırı senaryosunda toplam 99 kötücül kullanıcı): 500 epoch sonunda **%93.29 doğruluk (accuracy)** ve **0.230025 ortalama kayıp** elde edilmiş; 5 tehdit senaryosundan **4'ü** sınıflandırılabilmiştir.
- **Çalışmanın Eksikleri:**
  - **Reaktif (hasar sonrası) analiz:** Günlük/oturum sonu loglar üzerinden çalıştığı için saldırgan kritik komutu çalıştırıp veriyi sızdırdıktan sonra tespit yapar.
  - **Yüksek Yanlış Pozitif (FP) ve Eksik Metrikler:** Yazarlar baseline dışındaki yeni meşru IT davranışlarının yüksek yanlış alarma yol açtığını belirtmekte; ayrıca dengesiz veri setlerinde kritik olan AUC, FPR, Precision, Recall ve F1 metrikleri raporlanmamıştır.
  - Logların değiştirilemez olduğu ve çalışanların iş birliği yapmadığı varsayılır; kullanıcının fiziksel yazım biyometrisi analiz edilmez.
- **Bizim Projemizin Artısı:**
  - Komut henüz çalıştırılıp zarar vermeden önce **tuş vuruşu (milisaniye) seviyesinde proaktif tespit** yapar ve Linux terminal katmanında oturumu anında sonlandırarak sızıntıyı önler.

---

### Çalışma 5: Lopez & Sartipi (2020) — Denetimsiz LSTM ile İç Tehdit Tespiti
- **Künye (BAİBÜ Formatı):** Lopez, E., Sartipi, K., “Detecting the Insider Threat with Long Short Term Memory (LSTM) Neural Networks”, ***arXiv preprint arXiv:2007.11956***, (2020).
- **Doğrulanmış Bağlantılar:** DOI: https://doi.org/10.48550/arXiv.2007.11956 | arXiv PDF (HTTP 200): https://arxiv.org/pdf/2007.11956.pdf
- **Yerel PDF:** `docs/papers/Lopez_Sartipi_2020_Insider_Threat_LSTM.pdf`
- **Amaç ve Mantık:** Önceden etiketlenmiş normallik temeli olmadan, çok büyük ham kimlik doğrulama loglarında denetimsiz LSTM ile güvenlik analistinin arama uzayını daraltmayı hedefler. Apache Spark + KNIME/Keras (NVIDIA DGX-1) üzerinde her kullanıcı için `(Kullanıcı, Kaynak PC, Hedef PC)` üçlüleri one-hot kodlanır; `windowSize = 30` olaydan sonraki olayı tahmin eden **2 katmanlı 100 birimli LSTM + Dense(1000) + Softmax** ağı eğitilir. En düşük olasılıklı yanlış tahminler tehdit adayı olarak sıralanır.
- **PDF'ten Doğrulanmış Sayısal Bulgular:**
  - *LANL (Los Alamos National Laboratory)* veri setindeki **1.051.000.000 (>1 milyar)** kimlik doğrulama kaydı arasından 4 temsili kullanıcı incelenmiştir (`U3005`, `U737`, `U748`, `U213`).
  - Olay tahmini **ROC AUC:** `U3005` için **0.761**, `U737` için **0.717**, `U748` için **0.687**.
  - En düşük olasılıklı ilk 10 kaydın `U3005`'te **5'i**, `U737`'de **2'si** gerçek red-team saldırı kaydı çıkmıştır. Eğitim süresi tek kullanıcı için 2 dk 14 sn ile **34 dk 45 sn** arasında değişmiştir.
- **Çalışmanın Eksikleri:**
  - **İnsan analist bağımlılığı:** Otomatik eşik veya otonom engelleme yoktur; yalnızca analistin inceleyeceği sıralı bir liste üretir.
  - **Dar değerlendirme ve ölçeklenme maliyeti:** 12.000+ kullanıcı arasından yalnızca 2 tehditli kullanıcı incelenmiş; one-hot sözlük boyutu büyüdükçe (182 $\to$ 812) DGX-1 üzerinde dahi eğitim süresi 5 kat artmıştır.
- **Bizim Projemizin Artısı:**
  - İnsan analist beklemeden **PPO otonom karar motoru** ile gerçek zamanlı ve 5 kademeli savunma uygular; hafif mimarisiyle standart bir sunucu CPU'sunda `< %5` kaynak kullanımıyla çalışır.

---

## 3. Ayak: Pekiştirmeli Öğrenme (DRL / PPO) ile Otonom Siber Savunma

### Çalışma 6 (Algoritmik Temel): Schulman, Wolski, Dhariwal, Radford & Klimov (2017) — PPO
- **Künye (BAİBÜ Formatı):** Schulman, J., Wolski, F., Dhariwal, P., Radford, A., Klimov, O., “Proximal Policy Optimization Algorithms”, ***arXiv preprint arXiv:1707.06347***, 1-12, (2017).
- **Doğrulanmış Bağlantılar:** arXiv PDF (HTTP 200): https://arxiv.org/pdf/1707.06347.pdf
- **Yerel PDF:** `docs/papers/Schulman_et_al_2017_PPO.pdf`
- **Amaç ve Mantık:** TRPO'nun karmaşık ikinci dereceden optimizasyonuna gerek kalmadan, yalnızca birinci dereceden (Adam/SGD) optimizasyonla kararlı politika güncellemeleri sağlamak için politika olasılık oranını $r_t(\theta)$ kırpan amaç fonksiyonunu önerir:
  $$L^{CLIP}(\theta) = \hat{\mathbb{E}}_t\left[\min\left(r_t(\theta)\hat{A}_t, \text{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon)\hat{A}_t\right)\right]$$
- **PDF'ten Doğrulanmış Sayısal Bulgular:** 7 MuJoCo görevinde kırpmasız skor `-0.39` iken **$\epsilon = 0.2$ kırpma ile `0.82`** en iyi skoru almış; 49 Atari oyununda öğrenme hızında **30/49** ile ACER (18) ve A2C'yi (1) geçmiştir.
- **Bizim Projedeki Yeri:** `Stable-Baselines3` üzerinden eğittiğimiz 5 aksiyonlu otonom savunma ajanının kararlı politika öğrenme algoritmasıdır (`src/rl_agent/train_rl.py`).

---

### Çalışma 7: Nguyen & Reddi (2023) — Siber Güvenlik İçin Derin Pekiştirmeli Öğrenme
- **Künye (BAİBÜ Formatı):** Nguyen, T. T., Reddi, V. J., “Deep Reinforcement Learning for Cyber Security”, ***IEEE Transactions on Neural Networks and Learning Systems (TNNLS)***, 34(8), 3779-3795, (2023).
- **Doğrulanmış Bağlantılar:** IEEE DOI: https://doi.org/10.1109/TNNLS.2021.3121870 | arXiv PDF (HTTP 200): https://arxiv.org/pdf/1906.05799.pdf
- **Yerel PDF:** `docs/papers/Nguyen_Reddi_2021_DRL_Cyber_Security.pdf`
- **Amaç ve Mantık:** Geleneksel makine öğrenmesi yöntemlerinin saldırıların büyük çoğunluğunu hasar oluştuktan sonra fark ettiğini (makalede aktarılan istatistiğe göre **%62**) vurgulayarak; CPS güvenliği, otonom host/network IDS ve oyun teorisi tabanlı savunmada DQN, Double DQN, A3C, TRPO ve PPO yaklaşımlarını sistematik olarak inceler.
- **Çalışmanın Eksikleri (Makalede Vurgulanan Boşluklar):**
  - Mevcut DRL-IDS çalışmalarının çoğu **canlı etkileşimli ortam yerine statik etiketli veri setleri** üzerinde kalmaktadır.
  - **Simülasyondan gerçek sisteme geçiş (Sim-to-Real)** boşluğu büyüktür; ayrıca **davranışsal biyometri (tuş vuruşu)** ile DRL tabanlı canlı SSH müdahalesini birleştiren bir uç nokta mimarisi ele alınmamıştır.
- **Bizim Projemizin Artısı:**
  - Doğrudan bu **Sim-to-Real** boşluğunu kapatarak, `Gymnasium` ortamında eğitilen PPO ajanını gerçek Ubuntu/Debian Linux sunucu üzerinde C sensörü, `SIGKILL` ve `iptables` ile uçtan uca çalıştırır.

---

### Çalışma 8: Palmer, Parry, Harrold & Willis (2023/2024) — Otonom Siber Savunmada DRL
- **Künye (BAİBÜ Formatı):** Palmer, G., Parry, C., Harrold, D. J. B., Willis, C., “Deep Reinforcement Learning for Autonomous Cyber Defence: A Survey”, ***arXiv preprint arXiv:2310.07745***, (2023/2024).
- **Doğrulanmış Bağlantılar:** DOI: https://doi.org/10.48550/arXiv.2310.07745 | arXiv PDF (HTTP 200): https://arxiv.org/pdf/2310.07745.pdf
- **Yerel PDF:** `docs/papers/Palmer_et_al_2023_DRL_Autonomous_Cyber_Defence.pdf`
- **Amaç ve Mantık:** CybORG (CAGE 1–4), CyberBattleSim, FARLAND, NASim/NASimEmu, PrimAITE ve YAWNING TITAN gibi 6 ana ACD ortamını 11 kritere göre değerlendirir. Standart DRL'in yüksek boyutlu gözlem uzaylarında ölçeklenemediğini göstererek (küçük **CAGE 2** ağında dahi Blue gözlem vektörü **11.293 özellik** içerir) **System-of-Systems** yaklaşımını — yani kenarda özel bir ML tespit modeli + üzerinde kompakt durum vektörüyle karar veren DRL ajanı — ve 8 açık araştırma sorusunu (Q1–Q8) ortaya koyar.
- **Çalışmanın Eksikleri (Açık Araştırma Sorunları):**
  - Mevcut ACD ortamlarından hiçbiri 11 gerçekçilik kriterinin tamamını karşılamamaktadır; gerçek üretim altyapılarında yanlış pozitif müdahale maliyeti (meşru kullanıcı kesintisi) ve SOC/SIEM açıklanabilirliği açık sorundur.
- **Bizim Projemizin Artısı:**
  - Mimarimiz (`C Sensör → PyTorch LSTM Risk/EMA/Streak → Kompakt Durum Vektörü → PPO Ajanı`), Palmer vd.'nin kavramsallaştırdığı **System-of-Systems** tasarımının doğrudan gerçek Linux ortamına uygulanmış halidir.
  - Yanlış pozitif maliyeti hem PPO ödül fonksiyonu hem düşünme molası/streak filtresiyle minimize edilmiş, her karar **Wazuh SIEM + MITRE ATT&CK T1078** loglarıyla tam denetlenebilir hale getirilmiştir.

---

### Çalışma 9: Madsen, Grov, Mancini, Baksaas & Sommervoll (2024) — Olay Müdahalesinde RL (Sim-to-Real)
- **Künye (BAİBÜ Formatı):** Madsen, H., Grov, G., Mancini, F., Baksaas, M., Sommervoll, Å. Å., “Exploring Reinforcement Learning for Incident Response in Autonomous Military Vehicles”, ***arXiv preprint arXiv:2410.21407***, (2024).
- **Doğrulanmış Bağlantılar:** DOI: https://doi.org/10.48550/arXiv.2410.21407 | arXiv PDF (HTTP 200): https://arxiv.org/pdf/2410.21407.pdf
- **Yerel PDF:** `docs/papers/Madsen_et_al_2024_RL_Incident_Response.pdf`
- **Amaç ve Mantık:** SOC bağlantısı olmayan otonom kara araçlarında (UGV) güvenlik, emniyet ve görev sürekliliği dengesini koruyan otonom olay müdahale ajanları eğitmeyi hedefler. Basit **Gymnasium** simülasyonunda Q-learning ve Stable-Baselines3 **DQN** eğitilip (normal sürüşte gereksiz müdahaleye `-10` ceza, `Do nothing` için `+1`, hedefe `+50`), önce ROS tabanlı THeMIS simülatörüne (*Sim-to-Sim*) sonra gerçek **Milrem THeMIS 4.5** askeri aracına (*Sim-to-Real*) aktarılmıştır.
- **PDF'ten Doğrulanmış Sayısal Bulgular:**
  - Basit simülasyonda (Tablo 3, 3 epizot ort.): Deney 1'de DQN `-107.67` (Q-learning `-181.46`, rastgele `~ -2400`); Deney 2'de DQN `-262.22` (Q-learning `-409.95`) ortalama ödül elde etmiştir.
  - Gerçek Milrem THeMIS 4.5 UGV'de 2 günlük testte ROS komutları başarıyla çalışmış; ancak donanım gecikmeleri nedeniyle sarsıntılı hızlanma/frenleme geçişleri gözlenmiştir.
- **Çalışmanın Eksikleri:**
  - **Saldırı tespitinin başka bir sistemce kusursuz yapıldığı varsayılmıştır** (tespit modülü yoktur).
  - Gerçek donanımda nicel performans/gecikme kıyaslaması yapılmamış; kapsamı askeri araç bileşenleriyle sınırlı olup insan operatörlerin **SSH/terminal iç tehditlerini ve davranışsal biyometriyi** kapsamamaktadır.
- **Bizim Projemizin Artısı:**
  - Tespit katmanını dışarıya varsaymak yerine **PyTorch LSTM biyometrik anomali dedektörü** ile uçtan uca entegre eder; `Gymnasium → Gerçek Sistem` aktarımını kurumsal Linux SSH güvenliğine uygulayarak gerçek ortamda **29.54 ms** müdahale süresini nicel olarak doğrular.

---

## 4. Tez İçin Özet Karşılaştırma Tablosu (Tablo 2.1 Taslağı)

| Çalışma | Yıl | Temel Yöntem | Veri Seti / Ortam & Ana Bulgu | Temel Eksiklik (Boşluk) | Bizim Projemizin Artısı |
| :--- | :---: | :--- | :--- | :--- | :--- |
| Killourhy & Maxion [1] | 2009 | 14 Klasik ML/İstatistik | CMU (51 kişi, 20.400 sabit parola) | Sürekli izleme, derin öğrenme ve müdahale yok | LSTM ile sürekli SSH izleme + PPO otonom müdahale |
| Acien vd. (TypeNet) [2] | 2022 | 2-Katmanlı LSTM (Triplet) | Aalto (168K kişi, %1.2 EER); Clarkson II (%17.2–26.8 EER) | Çevrimdışı doğrulama; canlı sunucu, SIEM ve aksiyon yok | Canlı C sensör (`<%5` CPU) + PPO + Wazuh SIEM |
| Li vd. [3] | 2022 | $5\times42\times42$ KDI + CNN / CNN-GRU | Buffalo (%98.75 Acc); Clarkson II (%92.09 Acc, 0.0715 EER) | 42 tuş sınırı, yüksek maliyet, düşünme molası filtresi yok | Hafif 4 öznitelikli LSTM (`~4 ms`) + mola/streak filtresi |
| Ma & Rastogi (DANTE) [4] | 2020 | LSTM (Log Workflows) | CERT r5.2 (80M log, %93.29 Acc, 4/5 senaryo) | Reaktif (hasar sonrası), yüksek FP, AUC/FPR yok | Proaktif milisaniye tuş analizi, sızıntı olmadan kesme |
| Lopez & Sartipi [5] | 2020 | Denetimsiz 2-Katmanlı LSTM | LANL (>1 milyar auth log; AUC 0.717–0.761) | İnsan analist bağımlı, 2 kullanıcı testi, 34 dk/kişi eğitim | İnsan beklemeden 5 kademeli PPO otonom savunma |
| Nguyen & Reddi [6] | 2023 | DRL Survey (DQN/A3C/PPO) | Siber-fiziksel, IDS ve Oyun Teorisi sentezi | Statik veri setinde kalma, Sim-to-Real ve biyometri boşluğu | Gerçek Ubuntu sunucuda uçtan uca Sim-to-Real savunma |
| Palmer vd. [7] | 2024 | ACD-DRL Survey (POMDP) | CAGE 1–4 (11.293 boyut), CBS, FARLAND, PrimAITE | Gerçekçi ortam, düşük FP ve SIEM açıklanabilirlik eksikliği | System-of-Systems (LSTM+PPO) + Wazuh/MITRE T1078 |
| Madsen vd. [8] | 2024 | Q-Learning / SB3 DQN | Gymnasium $\to$ Milrem THeMIS 4.5 UGV (Sim-to-Real) | Tespit modülü yok (kusursuz varsayılır), SSH/biyometri yok | Entegre LSTM tespiti + PPO ile `29.54 ms` SSH müdahalesi |
| **Önerilen Sistem (Bu Tez)** | **2026** | **C Sensör + PyTorch LSTM + SB3 PPO** | **CMU + Canlı Ubuntu SSH (`29.54 ms` SLA, `<%5` CPU)** | — | **Proaktif Biyometri + 5 Kademeli Otonom Müdahale + Wazuh SIEM** |

---

## 5. Literatür Sentezi (Tez Bölüm 2 Sonuç Paragrafı / Jüri Savunma Özeti)

> Literatür incelendiğinde; davranışsal tuş biyometrisi çalışmaları (*Killourhy & Maxion 2009, Acien vd. 2022, Li vd. 2022*) yüksek doğrulukla kimlik doğrulama yapabilmekte ancak canlı Linux/SSH sunucu entegrasyonu, düşünme molası toleransı ve otonom müdahale sunmamaktadır. LSTM tabanlı iç tehdit tespit çalışmaları (*Ma & Rastogi 2020, Lopez & Sartipi 2020*) ise sistem logları üzerinden reaktif çalışmakta ve müdahale için insan güvenlik analistini beklemektedir. Derin pekiştirmeli öğrenme tabanlı otonom siber savunma çalışmaları (*Nguyen & Reddi 2023, Palmer vd. 2024, Madsen vd. 2024*) büyük ölçüde simülasyonlarda kalmakta veya saldırı tespit katmanını dışarıda varsaymaktadır. Bu tez çalışması, *Palmer vd.* tarafından önerilen **System-of-Systems** yaklaşımını temel alarak; milisaniye hassasiyetli **C tuş sensörü**, hafif **PyTorch LSTM** anomali tespiti, **Stable-Baselines3 PPO** kademeli otonom savunma motoru (`SIGKILL` / `iptables`) ve **Wazuh SIEM (MITRE ATT&CK T1078)** entegrasyonunu tek bir gerçek zamanlı (`29.54 ms`, `< %5` CPU) uç nokta savunma mimarisinde birleştirerek literatürdeki bu üç boşluğu eşzamanlı olarak kapatmaktadır.
