# 📚 Proje Referansları, Doğrulanmış Linkler ve Kullanılan Kısımlar

Bu doküman, **Sunucu Güvenliğinde İç Tehditlerin Biyometrik Analiz ile Tespiti ve Otonom Müdahale Mimarisi** bitirme projesinde kullanılan tüm akademik makaleleri, veri setlerini, yazılım kütüphanelerini ve sistem standartlarını; **erişim doğrulamaları**, **indirilen tam metin PDF'ler** ve **projenin hangi kısmında nasıl kullanıldıkları** ile birlikte listeler.

> **Not:** `docs/papers/*.pdf` dosyaları `.gitignore` kuralı (`*.pdf`) nedeniyle GitHub reposuna yüklenmez, yalnızca yerel tez çalışmanız için bilgisayarınızda saklanır.

---

## 1. İndirilen Açık Erişimli Akademik Makaleler (`docs/papers/`)

| Dosya | Makale | Boyut | Doğrulanan Kaynak (HTTP 200) |
| :--- | :--- | :---: | :--- |
| `docs/papers/Schulman_et_al_2017_PPO.pdf` | Schulman vd. (2017) – PPO | 2855 KB | https://arxiv.org/pdf/1707.06347.pdf |
| `docs/papers/Paszke_et_al_2019_PyTorch.pdf` | Paszke vd. (2019) – PyTorch | 371.9 KB | https://arxiv.org/pdf/1912.01703.pdf |
| `docs/papers/Raffin_et_al_2021_Stable_Baselines3.pdf` | Raffin vd. (2021) – Stable-Baselines3 | 243.4 KB | https://jmlr.org/papers/volume22/20-1364/20-1364.pdf |
| `docs/papers/Pedregosa_et_al_2011_Scikit_Learn.pdf` | Pedregosa vd. (2011) – Scikit-learn | 41.3 KB | https://jmlr.org/papers/volume12/pedregosa11a/pedregosa11a.pdf |
| `docs/papers/Acien_et_al_2022_TypeNet_Keystroke_Biometrics.pdf` | Acien vd. (2022) – TypeNet (IEEE TBIOM) | 4228.5 KB | https://arxiv.org/pdf/2101.05570.pdf |
| `docs/papers/Li_et_al_2022_FreeText_Keystroke_Dynamics.pdf` | Li vd. (2022) – Free-Text Keystroke (Springer) | 592.2 KB | https://arxiv.org/pdf/2107.07009.pdf |
| `docs/papers/Ma_Rastogi_2020_DANTE_Insider_Threat_LSTM.pdf` | Ma & Rastogi (2020) – DANTE (IEEE TrustCom) | 282.7 KB | https://arxiv.org/pdf/2102.05600.pdf |
| `docs/papers/Lopez_Sartipi_2020_Insider_Threat_LSTM.pdf` | Lopez & Sartipi (2020) – Insider Threat LSTM | 1003.0 KB | https://arxiv.org/pdf/2007.11956.pdf |
| `docs/papers/Nguyen_Reddi_2021_DRL_Cyber_Security.pdf` | Nguyen & Reddi (2023) – DRL Cyber Security (IEEE TNNLS) | 2136.5 KB | https://arxiv.org/pdf/1906.05799.pdf |
| `docs/papers/Palmer_et_al_2023_DRL_Autonomous_Cyber_Defence.pdf` | Palmer vd. (2023) – DRL Autonomous Cyber Defence | 3576.7 KB | https://arxiv.org/pdf/2310.07745.pdf |
| `docs/papers/Madsen_et_al_2024_RL_Incident_Response.pdf` | Madsen vd. (2024) – RL Incident Response | 929.8 KB | https://arxiv.org/pdf/2410.21407.pdf |

*(Killourhy & Maxion 2009 ve Hochreiter & Schmidhuber 1997 makaleleri yayıncı telif/ücretli erişim duvarı arkasında olduğundan yerel PDF indirilmemiştir; kalıcı DOI ve akademik indeks linkleri aşağıdadır. Üniversite/kütüphane ağı üzerinden IEEE Xplore / MIT Press'ten doğrudan indirilebilir.)*

---

## 2. Doğrulanmış Referanslar ve Projede Kullanılan Kısımlar

### [1] Killourhy, K. S., & Maxion, R. A. (2009) — Keystroke Dynamics Benchmark & Veri Seti
- **Makale (Kalıcı IEEE DOI):** https://doi.org/10.1109/DSN.2009.5270346
- **Akademik İndeks (Semantic Scholar):** https://www.semanticscholar.org/paper/Comparing-anomaly-detection-algorithms-for-keystroke-Killourhy-Maxion/8549c708f1b408ffaeb93f9e8114a7f413665f31
- **Erişilebilir Veri Seti Aynası (HTTP 200 – Doğrulandı):** https://github.com/njanakiev/keystroke-biometrics/blob/master/data/DSL-StrongPasswordData.csv
  *(Not: Orijinal `cs.cmu.edu/~keystroke/` sunucusu DNS/ağ kaynaklı erişim hatası verebildiğinden tezde kalıcı IEEE DOI + erişilebilir GitHub veri seti aynası esas alınmıştır.)*
- **Projede Kullanılan Kısım:**
  - 51 farklı kullanıcıdan toplanan 20.400 örneklik `DSL-StrongPasswordData.csv` veri seti (`H.*` Hold/Dwell Time ve `DD.*` / `UD.*` Flight Time sütunları).
  - Yetkili kullanıcı (Class 0, örn. `s002`) ile taklitçi/iç tehdit (Class 1, diğer 50 kullanıcı) ayrımı ve anomali tespiti değerlendirme yaklaşımı.
  - **Kod karşılığı:** `src/feature_extraction/dataset_loader.py`, `src/models/train_lstm.py`.

### [2] Hochreiter, S., & Schmidhuber, J. (1997) — Long Short-Term Memory (LSTM)
- **Kalıcı DOI (MIT Press):** https://doi.org/10.1162/neco.1997.9.8.1735
- **ResearchGate Kaydı:** https://www.researchgate.net/publication/13853244_Long_Short-Term_Memory
- **Projede Kullanılan Kısım:**
  - Uzun vadeli bağımlılıkları (long-term dependencies) kaybolan gradyan (vanishing gradient) sorunu olmadan modelleyen kapılı bellek hücresi (input, forget, output gates) mimarisi.
  - 30 tuşluk kayar pencere (`window_size=30`) üzerindeki ardışık yazım dinamiklerini (Dwell, Flight, Velocity, Pause) zaman serisi olarak işleyip `[0, 1]` aralığında anlık anomali risk skoru üretme.
  - **Kod karşılığı:** `src/models/lstm_detector.py`, `checkpoints/lstm_anomaly_model.pt`.

### [3] Schulman, J., vd. (2017) — Proximal Policy Optimization (PPO)
- **Doğrulanan Linkler (HTTP 200):** https://arxiv.org/abs/1707.06347 | **Yerel PDF:** `docs/papers/Schulman_et_al_2017_PPO.pdf`
- **Projede Kullanılan Kısım:**
  - Bölüm 3 (*Clipped Surrogate Objective* — $L^{CLIP}(\theta)$): Politika güncellemelerini kararlı tutan kırpılmış amaç fonksiyonu ile siber savunma ortamında dengeli karar politikası öğrenimi.
  - Risk skoru, üssel hareketli ortalama (EMA) ve ardışık anomali serisi (`streak`) durum vektörüne göre 5 aşamalı savunma eylemlerinden (`ALLOW`, `AUDIT_INCREASE`, `RATE_LIMIT`, `TERMINATE_SESSION`, `ISOLATE_IP`) en uygun olanı seçme.
  - **Kod karşılığı:** `src/rl_agent/train_rl.py`, `src/rl_agent/agent.py`, `checkpoints/sb3_ppo_defense.zip`.

### [4] Paszke, A., vd. (2019) — PyTorch Derin Öğrenme Kütüphanesi
- **Doğrulanan Linkler (HTTP 200):** https://pytorch.org/ | https://arxiv.org/abs/1912.01703 | **Yerel PDF:** `docs/papers/Paszke_et_al_2019_PyTorch.pdf`
- **Projede Kullanılan Kısım:**
  - `torch.nn.LSTM`, `torch.nn.Linear`, `BCEWithLogitsLoss`, CUDA (RTX 2060 / Colab T4) hızlandırmalı eğitim ve CPU üzerinde `< 5 ms` gerçek zamanlı inferans altyapısı.
  - **Kod karşılığı:** `src/models/lstm_detector.py`, `src/models/train_lstm.py`.

### [5] Raffin, A., vd. (2021) — Stable-Baselines3 (SB3)
- **Doğrulanan Linkler (HTTP 200):** https://github.com/DLR-RM/stable-baselines3 | https://stable-baselines3.readthedocs.io/ | **Yerel PDF:** `docs/papers/Raffin_et_al_2021_Stable_Baselines3.pdf`
- **Projede Kullanılan Kısım:**
  - `stable_baselines3.PPO` (`MlpPolicy`) uygulaması, model serileştirme (`.zip` checkpoint) ve deterministik canlı tahmin (`model.predict(..., deterministic=True)`).
  - **Kod karşılığı:** `src/rl_agent/train_rl.py`, `src/rl_agent/agent.py`.

### [6] Farama Foundation (2024) — Gymnasium
- **Doğrulanan Link (HTTP 200):** https://gymnasium.farama.org/
- **Projede Kullanılan Kısım:**
  - `gymnasium.Env`, `spaces.Box` (sürekli gözlem uzayı) ve `spaces.Discrete(5)` (5 savunma aksiyonu) arayüzleriyle özel siber savunma simülasyon ortamının (`InsiderDefenseEnv`) oluşturulması.
  - **Kod karşılığı:** `src/rl_agent/env.py`.

### [7] Pedregosa, F., vd. (2011) — Scikit-learn
- **Doğrulanan Linkler (HTTP 200):** https://scikit-learn.org/ | **Yerel PDF:** `docs/papers/Pedregosa_et_al_2011_Scikit_Learn.pdf`
- **Projede Kullanılan Kısım:**
  - Model değerlendirme metrikleri (ROC/AUC, Confusion Matrix, False Positive Rate, F1-Score) ve veri bölme/normalizasyon araçları.
  - **Kod karşılığı:** `requirements.txt`, WP6 değerlendirme ve tez bulguları betikleri.

### [8] MITRE ATT&CK — Technique T1078 (Valid Accounts)
- **Doğrulanan Link (HTTP 200):** https://attack.mitre.org/techniques/T1078/
- **Projede Kullanılan Kısım:**
  - Çalınmış geçerli kimlik bilgileriyle (SSH kullanıcı adı/şifre veya anahtar) sisteme sızma tehdidinin sınıflandırılması ve Wazuh SIEM alarmlarında MITRE ATT&CK taksonomi eşleştirmesi.
  - **Kod karşılığı:** `config/wazuh_rule_sample.xml`, `docs/ui_screens/screen5_wazuh_siem.html`.

### [9] Wazuh SIEM & Linux Audit Framework (`auditd`)
- **Doğrulanan Linkler (HTTP 200):** https://wazuh.com/ | https://documentation.wazuh.com/ | https://github.com/linux-audit/audit-userspace
- **Projede Kullanılan Kısım:**
  - JSON tabanlı merkezi olay loglama (`/var/log/insider_defense/alerts.json`), özel Wazuh kural ID'leri (`100200–100203`) ve çekirdek seviyesi denetim entegrasyonu.
  - **Kod karşılığı:** `src/logging_siem/wazuh_logger.py`, `config/wazuh_rule_sample.xml`.

### [10] Netfilter / `iptables`
- **Doğrulanan Link (HTTP 200):** https://www.netfilter.org/projects/iptables/index.html
- **Projede Kullanılan Kısım:**
  - `ISOLATE_IP` eylemi tetiklendiğinde şüpheli kaynak IP adresinin otonom olarak `DROP` kuralı ile karantinaya alınması.
  - **Kod karşılığı:** `src/defense/firewall.py`.

### [11] Linux `systemd` Resource Control & POSIX (`termios` / `clock_gettime`)
- **Doğrulanan Linkler (HTTP 200):**
  - https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html
  - https://man7.org/linux/man-pages/man3/termios.3.html
  - https://man7.org/linux/man-pages/man2/clock_gettime.2.html
- **Projede Kullanılan Kısım:**
  - `termios` non-canonical (`~ICANON`) ham tuş yakalama ve `clock_gettime(CLOCK_MONOTONIC)` ile milisaniye hassasiyetinde zaman damgası üretimi (`src/sensor/keystroke_collector.c`).
  - `systemd` servis biriminde `CPUQuota=5%` ve `Restart=always` ile 7/24 kesintisiz, düşük kaynaklı çalışma garantisi (`config/systemd/insider-defense.service`).

### [12] Proje Açık Kaynak Deposu
- **Doğrulanan Link (HTTP 200):** https://github.com/selcukardaozcan/Insider-Threat-Biometric-Defense

---

## 3. BAİBÜ Tez Yazım Kılavuzu (Bölüm 3.11) Kaynakça Taslağı

> **Not:** Tez teslimi sırasında kaynak numaraları metin içindeki ilk geçiş sırasına göre güncellenmelidir.

[1]. Killourhy, K. S., Maxion, R. A., “Comparing Anomaly-Detection Algorithms for Keystroke Dynamics”, ***IEEE/IFIP International Conference on Dependable Systems & Networks (DSN)***, IEEE, Lisbon, 125-134, (2009).

[2]. Hochreiter, S., Schmidhuber, J., “Long Short-Term Memory”, ***Neural Computation***, 9(8), 1735-1780, (1997).

[3]. Schulman, J., Wolski, F., Dhariwal, P., Radford, A., Klimov, O., “Proximal Policy Optimization Algorithms”, ***arXiv preprint arXiv:1707.06347***, 1-12, (2017).

[4]. Paszke, A., Gross, S., Massa, F., Lerer, A., Bradbury, J., Chanan, G., Killeen, T., Lin, Z., Gimelshein, N., Antiga, L., Desmaison, A., Köpf, A., Yang, E., DeVito, Z., Raison, M., Tejani, A., Chilamkurthy, S., Steiner, B., Fang, L., Bai, J., Chintala, S., “PyTorch: An Imperative Style, High-Performance Deep Learning Library”, ***Advances in Neural Information Processing Systems (NeurIPS)***, 32, 8024-8035, (2019).

[5]. Raffin, A., Hill, A., Gleave, A., Kanervisto, A., Ernestus, M., Dormann, N., “Stable-Baselines3: Reliable Reinforcement Learning Implementations”, ***Journal of Machine Learning Research (JMLR)***, 22(268), 1-8, (2021).

[6]. Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., Duchesnay, E., “Scikit-learn: Machine Learning in Python”, ***Journal of Machine Learning Research (JMLR)***, 12, 2825-2830, (2011).

[7]. Farama Foundation, 2024, Gymnasium: A Standard API for Reinforcement Learning [online], https://gymnasium.farama.org/ (Ziyaret tarihi: 4 Aralık 2026).

[8]. MITRE Corporation, 2024, MITRE ATT&CK Technique T1078: Valid Accounts [online], https://attack.mitre.org/techniques/T1078/ (Ziyaret tarihi: 4 Aralık 2026).

[9]. Wazuh Inc., 2026, Wazuh Documentation – Open Source XDR and SIEM [online], https://documentation.wazuh.com/ (Ziyaret tarihi: 4 Aralık 2026).

[10]. Netfilter Core Team, 2026, The netfilter.org “iptables” Project [online], https://www.netfilter.org/projects/iptables/index.html (Ziyaret tarihi: 4 Aralık 2026).

[11]. Freedesktop.org, 2026, systemd.resource-control — Resource Control Unit Settings [online], https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html (Ziyaret tarihi: 4 Aralık 2026).

[12]. Linux man-pages Project, 2026, termios(3) and clock_gettime(2) — Linux Programmer's Manual [online], https://man7.org/linux/man-pages/man3/termios.3.html (Ziyaret tarihi: 4 Aralık 2026).

[13]. Acien, A., Morales, A., Monaco, J. V., Vera-Rodriguez, R., Fierrez, J., “TypeNet: Deep Learning Keystroke Biometrics”, ***IEEE Transactions on Biometrics, Behavior, and Identity Science***, 4(1), 57-70, (2022).

[14]. Li, J., Chang, H.-C., Stamp, M., “Free-Text Keystroke Dynamics for User Authentication”, ***Artificial Intelligence for Cybersecurity***, Springer, (2022).

[15]. Ma, Q., Rastogi, N., “DANTE: Predicting Insider Threat using LSTM on System Logs”, ***IEEE 19th International Conference on Trust, Security and Privacy in Computing and Communications (TrustCom)***, IEEE, Guangzhou, 1151-1156, (2020).

[16]. Lopez, E., Sartipi, K., “Detecting the Insider Threat with Long Short Term Memory (LSTM) Neural Networks”, ***arXiv preprint arXiv:2007.11956***, (2020).

[17]. Nguyen, T. T., Reddi, V. J., “Deep Reinforcement Learning for Cyber Security”, ***IEEE Transactions on Neural Networks and Learning Systems (TNNLS)***, 34(8), 3779-3795, (2023).

[18]. Palmer, G., Parry, C., Harrold, D. J. B., Willis, C., “Deep Reinforcement Learning for Autonomous Cyber Defence: A Survey”, ***arXiv preprint arXiv:2310.07745***, (2023).

[19]. Madsen, H., Grov, G., Mancini, F., Baksaas, M., Sommervoll, Å. Å., “Exploring Reinforcement Learning for Incident Response in Autonomous Military Vehicles”, ***arXiv preprint arXiv:2410.21407***, (2024).
