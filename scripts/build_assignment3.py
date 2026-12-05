"""
Assignment 3 (Final Software Design Document) Generator
Produces:
  - 6 standalone vector SVG UML 2.5 diagrams in `docs/uml/`
  - Complete 16-page HTML report `docs/assignment3_report.html`
    (Updated Assignment 1 + Updated Assignment 2 + 6 UML 2.5 Diagrams + Live Verification)
  - Ready for headless Chrome PDF compilation to `docs/selçuk_arda_özcan_ödev_3.pdf`
"""

import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOCS_DIR = os.path.join(BASE_DIR, "docs")
UML_DIR = os.path.join(DOCS_DIR, "uml")
os.makedirs(UML_DIR, exist_ok=True)


# ==============================================================================
# 6 PUBLICATION-GRADE VECTOR SVG UML 2.5 DIAGRAMS (EXACT CODEBASE ARCHITECTURE)
# ==============================================================================

SVG_USE_CASE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 500" width="920" height="500" font-family="Segoe UI, Arial, sans-serif">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#475569"/>
    </marker>
    <marker id="arr-open" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
      <path d="M 1 1 L 9 5 L 1 9" fill="none" stroke="#0284C7" stroke-width="1.6"/>
    </marker>
    <filter id="sh" x="-4%" y="-4%" width="108%" height="108%">
      <feDropShadow dx="0" dy="2" stdDeviation="2" flood-opacity="0.08"/>
    </filter>
  </defs>

  <rect width="920" height="500" fill="#FFFFFF" rx="8"/>

  <!-- System Boundary -->
  <rect x="195" y="18" width="530" height="464" rx="10" fill="#F8FAFC" stroke="#0284C7" stroke-width="2" filter="url(#sh)"/>
  <rect x="195" y="18" width="530" height="32" rx="10" fill="#0284C7"/>
  <rect x="195" y="38" width="530" height="12" fill="#0284C7"/>
  <text x="460" y="39" text-anchor="middle" fill="#FFFFFF" font-size="13" font-weight="700">Autonomous Insider Threat Biometric Defense System</text>

  <!-- ACTOR 1: Yetkili Sistem Yoneticisi (Top Left) -->
  <g stroke="#0F172A" stroke-width="2" fill="none">
    <circle cx="80" cy="85" r="14" fill="#E0F2FE"/>
    <line x1="80" y1="99" x2="80" y2="140"/>
    <line x1="56" y1="114" x2="104" y2="114"/>
    <line x1="80" y1="140" x2="62" y2="168"/>
    <line x1="80" y1="140" x2="98" y2="168"/>
  </g>
  <text x="80" y="186" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0F172A">Yetkili Sistem</text>
  <text x="80" y="201" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0F172A">Yöneticisi</text>

  <!-- ACTOR 2: Ic Tehdit / Saldirgan (Bottom Left) -->
  <g stroke="#B91C1C" stroke-width="2" fill="none">
    <circle cx="80" cy="320" r="14" fill="#FEE2E2"/>
    <line x1="80" y1="334" x2="80" y2="375"/>
    <line x1="56" y1="349" x2="104" y2="349"/>
    <line x1="80" y1="375" x2="62" y2="403"/>
    <line x1="80" y1="375" x2="98" y2="403"/>
  </g>
  <text x="80" y="421" text-anchor="middle" font-size="11.5" font-weight="700" fill="#991B1B">İç Tehdit /</text>
  <text x="80" y="436" text-anchor="middle" font-size="11.5" font-weight="700" fill="#991B1B">Saldırgan</text>

  <!-- ACTOR 3: Wazuh SIEM & auditd (Mid Right - External System) -->
  <rect x="762" y="252" width="146" height="68" rx="6" fill="#FEF3C7" stroke="#D97706" stroke-width="2"/>
  <text x="835" y="272" text-anchor="middle" font-size="9.5" fill="#92400E" font-style="italic">&lt;&lt;external system&gt;&gt;</text>
  <text x="835" y="290" text-anchor="middle" font-size="11.5" font-weight="700" fill="#78350F">Wazuh SIEM 4.14</text>
  <text x="835" y="307" text-anchor="middle" font-size="10.2" font-weight="600" fill="#92400E">&amp; Linux auditd</text>

  <!-- ACTOR 4: SOC Analisti (Bottom Right) -->
  <g stroke="#0F172A" stroke-width="2" fill="none">
    <circle cx="838" cy="358" r="13" fill="#DCFCE7"/>
    <line x1="838" y1="371" x2="838" y2="408"/>
    <line x1="816" y1="384" x2="860" y2="384"/>
    <line x1="838" y1="408" x2="821" y2="434"/>
    <line x1="838" y1="408" x2="855" y2="434"/>
  </g>
  <text x="838" y="451" text-anchor="middle" font-size="11" font-weight="700" fill="#0F172A">SOC Analisti /</text>
  <text x="838" y="466" text-anchor="middle" font-size="11" font-weight="700" fill="#0F172A">Güv. Mühendisi</text>

  <!-- USE CASES -->
  <!-- UC1 -->
  <ellipse cx="325" cy="94" rx="108" ry="25" fill="#E0F2FE" stroke="#0284C7" stroke-width="1.8"/>
  <text x="325" y="91" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0F172A">UC1: Şeffaf SSH Oturumu</text>
  <text x="325" y="106" text-anchor="middle" font-size="9.5" fill="#334155">Açma &amp; Komut Çalıştırma</text>

  <!-- UC2 -->
  <ellipse cx="325" cy="176" rx="108" ry="25" fill="#E0F2FE" stroke="#0284C7" stroke-width="1.8"/>
  <text x="325" y="173" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0F172A">UC2: Kişisel Biyometri</text>
  <text x="325" y="188" text-anchor="middle" font-size="9.5" fill="#334155">Profili Kaydı (enroll)</text>

  <!-- UC3 -->
  <ellipse cx="575" cy="94" rx="115" ry="25" fill="#EDE9FE" stroke="#7C3AED" stroke-width="1.8"/>
  <text x="575" y="91" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0F172A">UC3: Gerçek Zamanlı LSTM</text>
  <text x="575" y="106" text-anchor="middle" font-size="9.5" fill="#334155">Anomali &amp; Risk Skorlama</text>

  <!-- UC4 -->
  <ellipse cx="575" cy="188" rx="115" ry="26" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.8"/>
  <text x="575" y="184" text-anchor="middle" font-size="10.5" font-weight="700" fill="#7F1D1D">UC4: PPO Kademeli Otonom</text>
  <text x="575" y="199" text-anchor="middle" font-size="9.5" fill="#991B1B">Müdahale (SIGKILL / iptables)</text>

  <!-- UC5 -->
  <ellipse cx="325" cy="340" rx="108" ry="25" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.8"/>
  <text x="325" y="337" text-anchor="middle" font-size="10.5" font-weight="700" fill="#7F1D1D">UC5: Çalınmış Kimlik ile</text>
  <text x="325" y="352" text-anchor="middle" font-size="9.5" fill="#991B1B">SSH Sızma / Bot Enjeksiyonu</text>

  <!-- UC7 -->
  <ellipse cx="575" cy="286" rx="115" ry="25" fill="#FEF3C7" stroke="#D97706" stroke-width="1.8"/>
  <text x="575" y="283" text-anchor="middle" font-size="10.5" font-weight="700" fill="#78350F">UC7: SIEM Alarm Üretimi</text>
  <text x="575" y="298" text-anchor="middle" font-size="9.5" fill="#92400E">(Rules 100200-100203 / T1078)</text>

  <!-- UC6 -->
  <ellipse cx="575" cy="374" rx="115" ry="25" fill="#DCFCE7" stroke="#16A34A" stroke-width="1.8"/>
  <text x="575" y="371" text-anchor="middle" font-size="10.5" font-weight="700" fill="#14532D">UC6: Politika, Whitelist</text>
  <text x="575" y="386" text-anchor="middle" font-size="9.5" fill="#166534">&amp; IP Unblock Yönetimi</text>

  <!-- UC8 -->
  <ellipse cx="445" cy="444" rx="128" ry="23" fill="#F1F5F9" stroke="#475569" stroke-width="1.6"/>
  <text x="445" y="441" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0F172A">UC8: Çok Kullanıcılı Hot-Reload</text>
  <text x="445" y="455" text-anchor="middle" font-size="9.5" fill="#475569">&amp; CLI Sistem İzleme (status/logs)</text>

  <!-- ASSOCIATIONS -->
  <line x1="112" y1="114" x2="217" y2="94" stroke="#334155" stroke-width="1.6"/>
  <line x1="112" y1="128" x2="217" y2="176" stroke="#334155" stroke-width="1.6"/>
  <line x1="112" y1="350" x2="217" y2="340" stroke="#B91C1C" stroke-width="1.6"/>

  <line x1="762" y1="286" x2="690" y2="286" stroke="#D97706" stroke-width="1.8"/>

  <line x1="810" y1="382" x2="682" y2="296" stroke="#15803D" stroke-width="1.5"/>
  <line x1="810" y1="392" x2="690" y2="374" stroke="#15803D" stroke-width="1.6"/>
  <line x1="810" y1="406" x2="573" y2="444" stroke="#475569" stroke-width="1.5"/>

  <!-- INCLUDE / EXTEND DASHED RELATIONSHIPS (ZERO CROSSING) -->
  <line x1="433" y1="94" x2="458" y2="94" stroke="#0284C7" stroke-width="1.5" stroke-dasharray="5,3" marker-end="url(#arr-open)"/>
  <text x="446" y="86" text-anchor="middle" font-size="8.4" fill="#0369A1" font-style="italic">&lt;&lt;include&gt;&gt;</text>

  <line x1="362" y1="316" x2="508" y2="117" stroke="#0284C7" stroke-width="1.4" stroke-dasharray="5,3" marker-end="url(#arr-open)"/>
  <text x="415" y="230" text-anchor="middle" font-size="8.4" fill="#0369A1" font-style="italic">&lt;&lt;include&gt;&gt;</text>

  <line x1="575" y1="162" x2="575" y2="121" stroke="#DC2626" stroke-width="1.6" stroke-dasharray="5,3" marker-end="url(#arr-open)"/>
  <text x="622" y="139" text-anchor="middle" font-size="8.5" font-weight="600" fill="#B91C1C" font-style="italic">&lt;&lt;extend&gt;&gt;</text>
  <text x="622" y="150" text-anchor="middle" font-size="8" fill="#B91C1C">[streak &gt;= 3]</text>

  <line x1="575" y1="214" x2="575" y2="259" stroke="#D97706" stroke-width="1.6" stroke-dasharray="5,3" marker-end="url(#arr-open)"/>
  <text x="618" y="241" text-anchor="middle" font-size="8.5" fill="#B45309" font-style="italic">&lt;&lt;include&gt;&gt;</text>

  <line x1="325" y1="201" x2="395" y2="421" stroke="#475569" stroke-width="1.3" stroke-dasharray="5,3" marker-end="url(#arr-open)"/>
  <text x="328" y="274" text-anchor="middle" font-size="8.4" fill="#475569" font-style="italic">&lt;&lt;include&gt;&gt;</text>
</svg>"""


SVG_COMPONENT = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 500" width="920" height="500" font-family="Segoe UI, Arial, sans-serif">
  <defs>
    <marker id="c-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>
    </marker>
    <marker id="c-arr-blue" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0284C7"/>
    </marker>
    <marker id="c-arr-red" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#DC2626"/>
    </marker>
  </defs>

  <rect width="920" height="500" fill="#FFFFFF" rx="8"/>

  <!-- Layer 1: Sensor & IPC -->
  <rect x="18" y="18" width="245" height="295" rx="8" fill="#F0F9FF" stroke="#0284C7" stroke-width="1.6" stroke-dasharray="6,3"/>
  <text x="140" y="38" text-anchor="middle" font-size="11" font-weight="800" fill="#0369A1">1. ÇEKİRDEK / PTY SENSÖR KATMANI</text>

  <!-- Component: keystroke_collector.c -->
  <rect x="34" y="54" width="213" height="92" rx="6" fill="#FFFFFF" stroke="#0284C7" stroke-width="1.8"/>
  <rect x="224" y="61" width="14" height="16" fill="#E0F2FE" stroke="#0284C7" stroke-width="1.2"/>
  <rect x="220" y="64" width="6" height="4" fill="#FFFFFF" stroke="#0284C7" stroke-width="1"/>
  <rect x="220" y="70" width="6" height="4" fill="#FFFFFF" stroke="#0284C7" stroke-width="1"/>
  <text x="132" y="74" text-anchor="middle" font-size="9" fill="#0369A1" font-style="italic">&lt;&lt;component / C&gt;&gt;</text>
  <text x="132" y="92" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0F172A">keystroke_collector</text>
  <text x="132" y="110" text-anchor="middle" font-size="9.2" fill="#475569">forkpty() Şeffaf /bin/bash</text>
  <text x="132" y="124" text-anchor="middle" font-size="9.2" fill="#475569">CLOCK_MONOTONIC | ECHO Mask</text>
  <text x="132" y="138" text-anchor="middle" font-size="9.2" fill="#475569">PR_SET_PDEATHSIG(SIGKILL)</text>

  <!-- Component: CollectorDaemon -->
  <rect x="34" y="198" width="213" height="96" rx="6" fill="#FFFFFF" stroke="#0284C7" stroke-width="1.8"/>
  <rect x="224" y="205" width="14" height="16" fill="#E0F2FE" stroke="#0284C7" stroke-width="1.2"/>
  <rect x="220" y="208" width="6" height="4" fill="#FFFFFF" stroke="#0284C7" stroke-width="1"/>
  <rect x="220" y="214" width="6" height="4" fill="#FFFFFF" stroke="#0284C7" stroke-width="1"/>
  <text x="132" y="218" text-anchor="middle" font-size="9" fill="#0369A1" font-style="italic">&lt;&lt;component / Python&gt;&gt;</text>
  <text x="132" y="236" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0F172A">CollectorDaemon</text>
  <text x="132" y="254" text-anchor="middle" font-size="9.2" fill="#475569">AF_UNIX SOCK_DGRAM (0666)</text>
  <text x="132" y="268" text-anchor="middle" font-size="9.2" fill="#475569">/var/run/insider_sensor.sock</text>
  <text x="132" y="282" text-anchor="middle" font-size="9.2" fill="#475569">JSON Paket Ayrıştırma</text>

  <!-- Arrow C -> CollectorDaemon -->
  <line x1="140" y1="146" x2="140" y2="196" stroke="#0284C7" stroke-width="2" marker-end="url(#c-arr-blue)"/>
  <text x="202" y="175" text-anchor="middle" font-size="8.8" font-weight="600" fill="#0369A1">UDP IPC (&lt;1 ms)</text>

  <!-- Layer 2: AI Inference & Decision (System-of-Systems) -->
  <rect x="292" y="18" width="320" height="464" rx="8" fill="#F5F3FF" stroke="#7C3AED" stroke-width="1.6" stroke-dasharray="6,3"/>
  <text x="452" y="38" text-anchor="middle" font-size="11" font-weight="800" fill="#6D28D9">2. YAPAY ZEKA &amp; ORKESTRASYON (19.7 MB RAM)</text>

  <!-- FeatureExtractor -->
  <rect x="312" y="54" width="280" height="82" rx="6" fill="#FFFFFF" stroke="#7C3AED" stroke-width="1.8"/>
  <text x="452" y="72" text-anchor="middle" font-size="9" fill="#6D28D9" font-style="italic">&lt;&lt;component&gt;&gt;</text>
  <text x="452" y="90" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0F172A">FeatureExtractor &amp; SessionBuffer</text>
  <text x="452" y="107" text-anchor="middle" font-size="9.2" fill="#475569">30 Tuşluk Kayar Pencere (min_keys=8)</text>
  <text x="452" y="122" text-anchor="middle" font-size="9.2" fill="#475569">Düşünme Molası Tavanı (&gt;2000ms -&gt; 1200ms)</text>

  <!-- EdgeLSTMDetector -->
  <rect x="312" y="162" width="280" height="90" rx="6" fill="#FFFFFF" stroke="#7C3AED" stroke-width="1.8"/>
  <text x="452" y="180" text-anchor="middle" font-size="9" fill="#6D28D9" font-style="italic">&lt;&lt;component / Edge NumPy&gt;&gt;</text>
  <text x="452" y="198" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0F172A">EdgeLSTMDetector (Multi-User)</text>
  <text x="452" y="215" text-anchor="middle" font-size="9.2" fill="#475569">2-Katmanlı 64-Birim LSTM (2.24e-8 Eşitlik)</text>
  <text x="452" y="230" text-anchor="middle" font-size="9.2" fill="#475569">profiles/&lt;user&gt;.npz Sıcak Yükleme (Hot-Reload)</text>
  <text x="452" y="244" text-anchor="middle" font-size="9.2" font-weight="700" fill="#6D28D9">Ortalama İnferans: 4.11 ms | ROC-AUC: 0.9898</text>

  <!-- DefenseAgent (PPO) -->
  <rect x="312" y="278" width="280" height="86" rx="6" fill="#FFFFFF" stroke="#7C3AED" stroke-width="1.8"/>
  <text x="452" y="296" text-anchor="middle" font-size="9" fill="#6D28D9" font-style="italic">&lt;&lt;component / RL Policy&gt;&gt;</text>
  <text x="452" y="314" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0F172A">DefenseAgent (EdgePPOPolicy)</text>
  <text x="452" y="331" text-anchor="middle" font-size="9.2" fill="#475569">SB3 PPO MLP (4-&gt;64-&gt;64-&gt;5 Tanh) + Güvenlik Politikası</text>
  <text x="452" y="346" text-anchor="middle" font-size="9.2" fill="#475569">Durum: [Risk, EMA, Streak, Bağlam] | Streak &gt;= 3 Şartı</text>

  <!-- DefenseOrchestrator -->
  <rect x="312" y="390" width="280" height="76" rx="6" fill="#EDE9FE" stroke="#6D28D9" stroke-width="2"/>
  <text x="452" y="408" text-anchor="middle" font-size="9" fill="#5B21B6" font-style="italic">&lt;&lt;component / systemd Daemon&gt;&gt;</text>
  <text x="452" y="426" text-anchor="middle" font-size="11.5" font-weight="800" fill="#0F172A">DefenseOrchestrator</text>
  <text x="452" y="443" text-anchor="middle" font-size="9.2" fill="#334155">CPUQuota=5% | MemoryMax=512M | Restart=always</text>
  <text x="452" y="457" text-anchor="middle" font-size="9.2" fill="#334155">Oturum İzolasyonu &amp; Tekrarlı İhlal Eskalasyonu</text>

  <!-- Arrows inside Layer 2 -->
  <line x1="247" y1="246" x2="275" y2="246" stroke="#334155" stroke-width="1.8"/>
  <line x1="275" y1="246" x2="275" y2="95" stroke="#334155" stroke-width="1.8"/>
  <line x1="275" y1="95" x2="310" y2="95" stroke="#334155" stroke-width="1.8" marker-end="url(#c-arr)"/>

  <line x1="452" y1="136" x2="452" y2="160" stroke="#7C3AED" stroke-width="1.8" marker-end="url(#c-arr)"/>
  <line x1="452" y1="252" x2="452" y2="276" stroke="#7C3AED" stroke-width="1.8" marker-end="url(#c-arr)"/>
  <line x1="452" y1="364" x2="452" y2="388" stroke="#7C3AED" stroke-width="1.8" marker-end="url(#c-arr)"/>

  <!-- Layer 3: Actuators & SIEM -->
  <rect x="642" y="18" width="260" height="464" rx="8" fill="#FEF2F2" stroke="#DC2626" stroke-width="1.6" stroke-dasharray="6,3"/>
  <text x="772" y="38" text-anchor="middle" font-size="11" font-weight="800" fill="#991B1B">3. MÜDAHALE &amp; SIEM KATMANI</text>

  <!-- SessionManager -->
  <rect x="660" y="56" width="224" height="84" rx="6" fill="#FFFFFF" stroke="#DC2626" stroke-width="1.8"/>
  <text x="772" y="74" text-anchor="middle" font-size="9" fill="#B91C1C" font-style="italic">&lt;&lt;component / Actuator&gt;&gt;</text>
  <text x="772" y="92" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0F172A">SessionManager</text>
  <text x="772" y="109" text-anchor="middle" font-size="9.2" fill="#475569">Cerrahi PID SIGKILL (os.kill)</text>
  <text x="772" y="124" text-anchor="middle" font-size="9.2" fill="#475569">Kardeş Oturum Koruma Garantisi</text>

  <!-- FirewallManager -->
  <rect x="660" y="164" width="224" height="92" rx="6" fill="#FFFFFF" stroke="#DC2626" stroke-width="1.8"/>
  <text x="772" y="182" text-anchor="middle" font-size="9" fill="#B91C1C" font-style="italic">&lt;&lt;component / Netfilter&gt;&gt;</text>
  <text x="772" y="200" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0F172A">FirewallManager</text>
  <text x="772" y="217" text-anchor="middle" font-size="9.2" fill="#475569">iptables INSIDER_DEFENSE (DROP)</text>
  <text x="772" y="232" text-anchor="middle" font-size="9.2" fill="#475569">whitelist_ips + Otomatik TTL Unblock</text>
  <text x="772" y="246" text-anchor="middle" font-size="9.2" fill="#475569">Tekil Kural Tekilleştirme</text>

  <!-- WazuhLogger -->
  <rect x="660" y="280" width="224" height="88" rx="6" fill="#FFFBEB" stroke="#D97706" stroke-width="1.8"/>
  <text x="772" y="298" text-anchor="middle" font-size="9" fill="#B45309" font-style="italic">&lt;&lt;component / SIEM&gt;&gt;</text>
  <text x="772" y="316" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0F172A">WazuhLogger &amp; SIEM</text>
  <text x="772" y="333" text-anchor="middle" font-size="9.2" fill="#475569">/var/log/insider_defense/alerts.json</text>
  <text x="772" y="348" text-anchor="middle" font-size="9.2" fill="#475569">Wazuh 4.14.11 Rules 100200-100203</text>
  <text x="772" y="362" text-anchor="middle" font-size="9.2" fill="#92400E">MITRE T1078 / T1021.004 + auditd</text>

  <!-- CLI & Training Package -->
  <rect x="18" y="336" width="245" height="146" rx="8" fill="#ECFDF5" stroke="#059669" stroke-width="1.6" stroke-dasharray="6,3"/>
  <text x="140" y="356" text-anchor="middle" font-size="11" font-weight="800" fill="#047857">4. YÖNETİM CLI &amp; EĞİTİM</text>
  <rect x="34" y="368" width="213" height="100" rx="6" fill="#FFFFFF" stroke="#059669" stroke-width="1.8"/>
  <text x="140" y="386" text-anchor="middle" font-size="9" fill="#047857" font-style="italic">&lt;&lt;component / CLI&gt;&gt;</text>
  <text x="140" y="404" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0F172A">insider-defense CLI</text>
  <text x="140" y="421" text-anchor="middle" font-size="9.2" fill="#475569">serve | status | enroll | unblock</text>
  <text x="140" y="435" text-anchor="middle" font-size="9.2" fill="#475569">whitelist | add-tester | siem | test</text>
  <text x="140" y="450" text-anchor="middle" font-size="9.2" fill="#047857">install.sh Tek Satır VPS Kurulumu</text>

  <!-- Artifact Box: Config & Checkpoints -->
  <rect x="660" y="392" width="224" height="74" rx="6" fill="#F8FAFC" stroke="#475569" stroke-width="1.6"/>
  <text x="772" y="410" text-anchor="middle" font-size="9" fill="#475569" font-style="italic">&lt;&lt;artifacts&gt;&gt;</text>
  <text x="772" y="428" text-anchor="middle" font-size="10.8" font-weight="700" fill="#0F172A">config.yaml &amp; .npz Profilleri</text>
  <text x="772" y="445" text-anchor="middle" font-size="9" fill="#475569">edge_models.npz (231 KB)</text>
  <text x="772" y="459" text-anchor="middle" font-size="9" fill="#475569">profiles/&lt;user&gt;.npz + tests/ (8/8)</text>

  <!-- Arrows from Orchestrator to Layer 3 -->
  <line x1="592" y1="415" x2="624" y2="415" stroke="#DC2626" stroke-width="1.8"/>
  <line x1="624" y1="98" x2="624" y2="415" stroke="#DC2626" stroke-width="1.8"/>
  <line x1="624" y1="98" x2="658" y2="98" stroke="#DC2626" stroke-width="1.8" marker-end="url(#c-arr-red)"/>
  <line x1="624" y1="210" x2="658" y2="210" stroke="#DC2626" stroke-width="1.8" marker-end="url(#c-arr-red)"/>
  <line x1="624" y1="324" x2="658" y2="324" stroke="#D97706" stroke-width="1.8" marker-end="url(#c-arr)"/>
  <line x1="592" y1="432" x2="658" y2="432" stroke="#475569" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#c-arr)"/>

  <!-- Arrow CLI -> Orchestrator -->
  <line x1="247" y1="428" x2="310" y2="428" stroke="#059669" stroke-width="1.8" marker-end="url(#c-arr)"/>
</svg>"""


SVG_CLASS = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 535" width="940" height="535" font-family="Segoe UI, Arial, sans-serif">
  <defs>
    <marker id="cls-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>
    </marker>
    <marker id="cls-comp" viewBox="0 0 14 10" refX="1" refY="5" markerWidth="11" markerHeight="8" orient="auto">
      <path d="M 1 5 L 7 1 L 13 5 L 7 9 Z" fill="#0F172A"/>
    </marker>
  </defs>

  <rect width="940" height="535" fill="#FFFFFF" rx="8"/>

  <!-- CLASS 1: DefenseOrchestrator (Center Hub) -->
  <g>
    <rect x="315" y="18" width="310" height="168" rx="5" fill="#F0F9FF" stroke="#0284C7" stroke-width="2"/>
    <rect x="315" y="18" width="310" height="28" rx="5" fill="#0284C7"/>
    <text x="470" y="37" text-anchor="middle" fill="#FFFFFF" font-size="11.5" font-weight="800">DefenseOrchestrator</text>
    <line x1="315" y1="112" x2="625" y2="112" stroke="#0284C7" stroke-width="1.2"/>
    <text x="325" y="61" font-size="9.3" fill="#0F172A">- extractor: FeatureExtractor</text>
    <text x="325" y="75" font-size="9.3" fill="#0F172A">- user_models: Dict[str, (float, EdgeLSTMDetector)]</text>
    <text x="325" y="89" font-size="9.3" fill="#0F172A">- agent: DefenseAgent</text>
    <text x="325" y="103" font-size="9.3" fill="#0F172A">- terminated_sessions: Set[str] | ip_offense_count: Dict</text>
    <text x="325" y="128" font-size="9.3" font-weight="600" fill="#0369A1">+ process_keystroke_event(event: dict): dict</text>
    <text x="325" y="143" font-size="9.3" font-weight="600" fill="#0369A1">+ _get_model_for_user(username: str): Tuple</text>
    <text x="325" y="158" font-size="9.3" font-weight="600" fill="#0369A1">+ start_daemon(): void</text>
    <text x="325" y="173" font-size="9.3" font-weight="600" fill="#0369A1">- _discover_initial_profiles(): void</text>
  </g>

  <!-- CLASS 2: FeatureExtractor (Top Left) -->
  <g>
    <rect x="16" y="18" width="248" height="122" rx="5" fill="#FFFFFF" stroke="#475569" stroke-width="1.8"/>
    <rect x="16" y="18" width="248" height="26" rx="5" fill="#334155"/>
    <text x="140" y="36" text-anchor="middle" fill="#FFFFFF" font-size="11" font-weight="700">FeatureExtractor</text>
    <line x1="16" y1="86" x2="264" y2="86" stroke="#CBD5E1" stroke-width="1.2"/>
    <text x="24" y="58" font-size="9.2" fill="#0F172A">- window_size: int = 30</text>
    <text x="24" y="72" font-size="9.2" fill="#0F172A">- min_keys: int = 8 | sessions: Dict</text>
    <text x="24" y="102" font-size="9.2" fill="#1E293B">+ process_event(event: dict): ndarray</text>
    <text x="24" y="117" font-size="9.2" fill="#1E293B">+ clear_session(session_id: str): void</text>
  </g>

  <!-- CLASS 3: SessionBuffer (Mid Left) -->
  <g>
    <rect x="16" y="174" width="248" height="122" rx="5" fill="#FFFFFF" stroke="#475569" stroke-width="1.8"/>
    <rect x="16" y="174" width="248" height="26" rx="5" fill="#475569"/>
    <text x="140" y="192" text-anchor="middle" fill="#FFFFFF" font-size="11" font-weight="700">SessionBuffer</text>
    <line x1="16" y1="244" x2="264" y2="244" stroke="#CBD5E1" stroke-width="1.2"/>
    <text x="24" y="214" font-size="9.2" fill="#0F172A">- flight_times: deque(maxlen=30)</text>
    <text x="24" y="228" font-size="9.2" fill="#0F172A">- dwell_times: deque | timestamps: deque</text>
    <text x="24" y="260" font-size="9.2" fill="#1E293B">+ append(flight, dwell, ts): void</text>
    <text x="24" y="275" font-size="9.2" fill="#1E293B">+ extract_features(min_keys=8): ndarray</text>
    <text x="24" y="289" font-size="8.6" fill="#64748B">  /* Thinking pause &gt;2000ms -&gt; 1200ms */</text>
  </g>

  <!-- CLASS 4: CollectorDaemon (Bottom Left) -->
  <g>
    <rect x="16" y="330" width="248" height="106" rx="5" fill="#FFFFFF" stroke="#0284C7" stroke-width="1.6"/>
    <rect x="16" y="330" width="248" height="26" rx="5" fill="#0369A1"/>
    <text x="140" y="348" text-anchor="middle" fill="#FFFFFF" font-size="11" font-weight="700">CollectorDaemon</text>
    <line x1="16" y1="392" x2="264" y2="392" stroke="#CBD5E1" stroke-width="1.2"/>
    <text x="24" y="370" font-size="9.2" fill="#0F172A">- socket_path: str</text>
    <text x="24" y="384" font-size="9.2" fill="#0F172A">- sock: socket.AF_UNIX (0666)</text>
    <text x="24" y="408" font-size="9.2" fill="#1E293B">+ listen(callback: Callable): void</text>
    <text x="24" y="423" font-size="9.2" fill="#1E293B">+ close(): void</text>
  </g>

  <!-- CLASS 5: EdgeLSTMDetector (Mid Center-Left) -->
  <g>
    <rect x="292" y="228" width="214" height="132" rx="5" fill="#F5F3FF" stroke="#7C3AED" stroke-width="1.8"/>
    <rect x="292" y="228" width="214" height="26" rx="5" fill="#7C3AED"/>
    <text x="399" y="246" text-anchor="middle" fill="#FFFFFF" font-size="10.8" font-weight="700">EdgeLSTMDetector</text>
    <line x1="292" y1="306" x2="506" y2="306" stroke="#DDD6FE" stroke-width="1.2"/>
    <text x="300" y="268" font-size="9" fill="#0F172A">- w_ih_0, w_hh_0, b_0: ndarray</text>
    <text x="300" y="282" font-size="9" fill="#0F172A">- w_ih_1, w_hh_1, b_1: ndarray</text>
    <text x="300" y="296" font-size="9" fill="#0F172A">- fc0_w, fc3_w: ndarray (H=64)</text>
    <text x="300" y="322" font-size="9" fill="#4C1D95">+ predict_risk(feat): float [0..1]</text>
    <text x="300" y="337" font-size="9" fill="#4C1D95">- _run_lstm_layer(seq, ...): ndarray</text>
    <text x="300" y="351" font-size="8.4" fill="#6D28D9">  /* Zero-PyTorch NumPy BLAS */</text>
  </g>

  <!-- CLASS 6: DefenseAgent (Mid Center-Right) -->
  <g>
    <rect x="524" y="228" width="214" height="132" rx="5" fill="#F5F3FF" stroke="#7C3AED" stroke-width="1.8"/>
    <rect x="524" y="228" width="214" height="26" rx="5" fill="#6D28D9"/>
    <text x="631" y="246" text-anchor="middle" fill="#FFFFFF" font-size="10.8" font-weight="700">DefenseAgent</text>
    <line x1="524" y1="296" x2="738" y2="296" stroke="#DDD6FE" stroke-width="1.2"/>
    <text x="532" y="268" font-size="9" fill="#0F172A">- checkpoint_path: Optional[str]</text>
    <text x="532" y="282" font-size="9" fill="#0F172A">- model: EdgePPOPolicy</text>
    <text x="532" y="312" font-size="9" fill="#4C1D95">+ decide_action(obs): (int, str)</text>
    <text x="532" y="327" font-size="8.5" fill="#5B21B6">  /* Enforces streak &gt;= 3 cap */</text>
    <text x="532" y="342" font-size="8.5" fill="#5B21B6">  /* 0:ALLOW..4:ISOLATE_IP */</text>
  </g>

  <!-- CLASS 7: EdgePPOPolicy (Bottom Center) -->
  <g>
    <rect x="524" y="394" width="214" height="114" rx="5" fill="#FFFFFF" stroke="#7C3AED" stroke-width="1.6"/>
    <rect x="524" y="394" width="214" height="24" rx="5" fill="#8B5CF6"/>
    <text x="631" y="410" text-anchor="middle" fill="#FFFFFF" font-size="10.5" font-weight="700">EdgePPOPolicy</text>
    <line x1="524" y1="464" x2="738" y2="464" stroke="#DDD6FE" stroke-width="1.2"/>
    <text x="532" y="432" font-size="9" fill="#0F172A">- w0, b0: (64x4) | w2, b2: (64x64)</text>
    <text x="532" y="446" font-size="9" fill="#0F172A">- wa, ba: (5x64) Action Logits</text>
    <text x="532" y="480" font-size="9" fill="#4C1D95">+ predict(obs, deterministic): (int, None)</text>
    <text x="532" y="495" font-size="8.5" fill="#64748B">  /* Bit-exact SB3 MlpPolicy */</text>
  </g>

  <!-- CLASS 8: FirewallManager (Top Right) -->
  <g>
    <rect x="684" y="18" width="240" height="162" rx="5" fill="#FEF2F2" stroke="#DC2626" stroke-width="1.8"/>
    <rect x="684" y="18" width="240" height="26" rx="5" fill="#DC2626"/>
    <text x="804" y="36" text-anchor="middle" fill="#FFFFFF" font-size="11" font-weight="700">FirewallManager</text>
    <line x1="684" y1="104" x2="924" y2="104" stroke="#FECACA" stroke-width="1.2"/>
    <text x="692" y="58" font-size="9" fill="#0F172A">- backend: str = "iptables"</text>
    <text x="692" y="72" font-size="9" fill="#0F172A">- chain: str = "INSIDER_DEFENSE"</text>
    <text x="692" y="86" font-size="9" fill="#0F172A">- whitelist_ips: Set[str]</text>
    <text x="692" y="99" font-size="9" fill="#0F172A">- block_duration_minutes: float</text>
    <text x="692" y="119" font-size="9" fill="#991B1B">+ block_ip(ip: str): bool</text>
    <text x="692" y="133" font-size="9" fill="#991B1B">+ unblock_ip(ip: str): bool</text>
    <text x="692" y="147" font-size="9" fill="#991B1B">+ unblock_all(): bool</text>
    <text x="692" y="161" font-size="9" fill="#991B1B">+ list_blocked_ips(): List[str]</text>
    <text x="692" y="174" font-size="8.5" fill="#7F1D1D">- _schedule_unblock(ip): Timer</text>
  </g>

  <!-- CLASS 9: SessionManager (Bottom Right-Top) -->
  <g>
    <rect x="756" y="228" width="168" height="108" rx="5" fill="#FEF2F2" stroke="#DC2626" stroke-width="1.8"/>
    <rect x="756" y="228" width="168" height="26" rx="5" fill="#B91C1C"/>
    <text x="840" y="246" text-anchor="middle" fill="#FFFFFF" font-size="10.8" font-weight="700">SessionManager</text>
    <line x1="756" y1="286" x2="924" y2="286" stroke="#FECACA" stroke-width="1.2"/>
    <text x="764" y="270" font-size="9" fill="#0F172A">- is_linux: bool</text>
    <text x="764" y="302" font-size="9" fill="#991B1B">+ terminate_session(</text>
    <text x="764" y="316" font-size="9" fill="#991B1B">    session_id, user): bool</text>
    <text x="764" y="329" font-size="8.3" fill="#7F1D1D">  /* Surgical PID SIGKILL */</text>
  </g>

  <!-- CLASS 10: WazuhLogger (Bottom Right) -->
  <g>
    <rect x="756" y="370" width="168" height="138" rx="5" fill="#FFFBEB" stroke="#D97706" stroke-width="1.8"/>
    <rect x="756" y="370" width="168" height="26" rx="5" fill="#D97706"/>
    <text x="840" y="388" text-anchor="middle" fill="#FFFFFF" font-size="10.8" font-weight="700">WazuhLogger</text>
    <line x1="756" y1="436" x2="924" y2="436" stroke="#FDE68A" stroke-width="1.2"/>
    <text x="764" y="410" font-size="9" fill="#0F172A">- log_file: str</text>
    <text x="764" y="424" font-size="9" fill="#0F172A">- socket_path: str</text>
    <text x="764" y="452" font-size="9" fill="#92400E">+ log_event(event_type,</text>
    <text x="764" y="466" font-size="9" fill="#92400E">    user, session_id,</text>
    <text x="764" y="480" font-size="9" fill="#92400E">    src_ip, risk, action,</text>
    <text x="764" y="494" font-size="9" fill="#92400E">    latency, extra): void</text>
  </g>

  <!-- CLASS 11: DefenseEnv (Bottom Center-Left) -->
  <g>
    <rect x="292" y="394" width="214" height="114" rx="5" fill="#ECFDF5" stroke="#059669" stroke-width="1.6"/>
    <rect x="292" y="394" width="214" height="24" rx="5" fill="#059669"/>
    <text x="399" y="410" text-anchor="middle" fill="#FFFFFF" font-size="10.5" font-weight="700">DefenseEnv (Gymnasium)</text>
    <line x1="292" y1="454" x2="506" y2="454" stroke="#A7F3D0" stroke-width="1.2"/>
    <text x="300" y="432" font-size="9" fill="#0F172A">- observation_space: Box(4)</text>
    <text x="300" y="446" font-size="9" fill="#0F172A">- action_space: Discrete(5)</text>
    <text x="300" y="470" font-size="9" fill="#065F46">+ reset(seed): (obs, info)</text>
    <text x="300" y="485" font-size="9" fill="#065F46">+ step(action): (obs, r, done)</text>
    <text x="300" y="499" font-size="8.4" fill="#047857">  /* FP=-80, Neutralize=+50 */</text>
  </g>

  <!-- RELATIONSHIPS -->
  <!-- Orchestrator -> FeatureExtractor -->
  <line x1="315" y1="78" x2="266" y2="78" stroke="#0F172A" stroke-width="1.6" marker-start="url(#cls-comp)" marker-end="url(#cls-arr)"/>
  <text x="290" y="72" text-anchor="middle" font-size="8.5" fill="#334155">1</text>

  <!-- FeatureExtractor -> SessionBuffer (1..0..*) -->
  <line x1="140" y1="140" x2="140" y2="172" stroke="#0F172A" stroke-width="1.6" marker-start="url(#cls-comp)" marker-end="url(#cls-arr)"/>
  <text x="155" y="162" font-size="8.5" fill="#334155">0..*</text>

  <!-- Orchestrator -> CollectorDaemon -->
  <path d="M 315 150 L 278 150 L 278 380 L 266 380" fill="none" stroke="#0284C7" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#cls-arr)"/>

  <!-- Orchestrator -> EdgeLSTMDetector (1..0..*) -->
  <line x1="400" y1="186" x2="400" y2="226" stroke="#0F172A" stroke-width="1.6" marker-start="url(#cls-comp)" marker-end="url(#cls-arr)"/>
  <text x="415" y="213" font-size="8.5" fill="#334155">1..*</text>

  <!-- Orchestrator -> DefenseAgent -->
  <line x1="560" y1="186" x2="560" y2="226" stroke="#0F172A" stroke-width="1.6" marker-start="url(#cls-comp)" marker-end="url(#cls-arr)"/>
  <text x="572" y="213" font-size="8.5" fill="#334155">1</text>

  <!-- DefenseAgent -> EdgePPOPolicy -->
  <line x1="631" y1="360" x2="631" y2="392" stroke="#0F172A" stroke-width="1.6" marker-start="url(#cls-comp)" marker-end="url(#cls-arr)"/>

  <!-- DefenseEnv -> EdgePPOPolicy (trains) -->
  <line x1="506" y1="450" x2="522" y2="450" stroke="#059669" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#cls-arr)"/>

  <!-- Orchestrator -> FirewallManager -->
  <line x1="625" y1="90" x2="682" y2="90" stroke="#0F172A" stroke-width="1.6" marker-start="url(#cls-comp)" marker-end="url(#cls-arr)"/>

  <!-- Orchestrator -> SessionManager -->
  <path d="M 625 140 L 656 140 L 656 206 L 840 206 L 840 226" fill="none" stroke="#0F172A" stroke-width="1.6" marker-end="url(#cls-arr)"/>

  <!-- Orchestrator -> WazuhLogger -->
  <path d="M 625 162 L 646 162 L 646 215 L 748 215 L 748 425 L 754 425" fill="none" stroke="#D97706" stroke-width="1.6" marker-end="url(#cls-arr)"/>
</svg>"""


SVG_SEQUENCE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 530" width="940" height="530" font-family="Segoe UI, Arial, sans-serif">
  <defs>
    <marker id="sq-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0F172A"/>
    </marker>
    <marker id="sq-arr-red" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#DC2626"/>
    </marker>
    <marker id="sq-arr-ret" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 1 1 L 9 5 L 1 9" fill="none" stroke="#0284C7" stroke-width="1.5"/>
    </marker>
  </defs>

  <rect width="940" height="530" fill="#FFFFFF" rx="8"/>

  <!-- LIFELINE HEADERS -->
  <g font-size="10.2" font-weight="700" text-anchor="middle">
    <rect x="14" y="14" width="110" height="40" rx="5" fill="#E0F2FE" stroke="#0284C7" stroke-width="1.6"/>
    <text x="69" y="32" fill="#0F172A">SSH İstemci</text>
    <text x="69" y="46" font-size="8.5" fill="#0369A1">(Kullanıcı/Saldırgan)</text>

    <rect x="144" y="14" width="118" height="40" rx="5" fill="#E0F2FE" stroke="#0284C7" stroke-width="1.6"/>
    <text x="203" y="32" fill="#0F172A">C PTY Sensör</text>
    <text x="203" y="46" font-size="8.5" fill="#0369A1">(forkpty + bash)</text>

    <rect x="282" y="14" width="126" height="40" rx="5" fill="#EDE9FE" stroke="#7C3AED" stroke-width="1.6"/>
    <text x="345" y="32" fill="#0F172A">Orchestrator</text>
    <text x="345" y="46" font-size="8.5" fill="#6D28D9">(FeatureExtractor)</text>

    <rect x="428" y="14" width="118" height="40" rx="5" fill="#EDE9FE" stroke="#7C3AED" stroke-width="1.6"/>
    <text x="487" y="32" fill="#0F172A">Edge LSTM</text>
    <text x="487" y="46" font-size="8.5" fill="#6D28D9">(profiles/user.npz)</text>

    <rect x="566" y="14" width="112" height="40" rx="5" fill="#EDE9FE" stroke="#7C3AED" stroke-width="1.6"/>
    <text x="622" y="32" fill="#0F172A">PPO Ajanı</text>
    <text x="622" y="46" font-size="8.5" fill="#6D28D9">(DefenseAgent)</text>

    <rect x="698" y="14" width="110" height="40" rx="5" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.6"/>
    <text x="753" y="32" fill="#7F1D1D">Session / FW</text>
    <text x="753" y="46" font-size="8.5" fill="#B91C1C">(SIGKILL / iptables)</text>

    <rect x="826" y="14" width="100" height="40" rx="5" fill="#FEF3C7" stroke="#D97706" stroke-width="1.6"/>
    <text x="876" y="32" fill="#78350F">Wazuh SIEM</text>
    <text x="876" y="46" font-size="8.5" fill="#92400E">(Rules 100200-3)</text>
  </g>

  <!-- LIFELINE DASHED LINES -->
  <g stroke="#94A3B8" stroke-width="1.3" stroke-dasharray="5,4">
    <line x1="69" y1="54" x2="69" y2="515"/>
    <line x1="203" y1="54" x2="203" y2="515"/>
    <line x1="345" y1="54" x2="345" y2="515"/>
    <line x1="487" y1="54" x2="487" y2="515"/>
    <line x1="622" y1="54" x2="622" y2="515"/>
    <line x1="753" y1="54" x2="753" y2="515"/>
    <line x1="876" y1="54" x2="876" y2="515"/>
  </g>

  <!-- ACTIVATION BARS -->
  <rect x="198" y="72" width="10" height="390" fill="#BAE6FD" stroke="#0284C7" stroke-width="1"/>
  <rect x="340" y="96" width="10" height="392" fill="#DDD6FE" stroke="#7C3AED" stroke-width="1"/>

  <!-- STEP 1-2: Keystroke Capture -->
  <line x1="69" y1="80" x2="196" y2="80" stroke="#0F172A" stroke-width="1.6" marker-end="url(#sq-arr)"/>
  <text x="132" y="74" text-anchor="middle" font-size="9" font-weight="600" fill="#0F172A">1. Tuş Vuruşu (SSH TTY)</text>

  <line x1="208" y1="102" x2="338" y2="102" stroke="#0F172A" stroke-width="1.6" marker-end="url(#sq-arr)"/>
  <text x="273" y="96" text-anchor="middle" font-size="8.8" fill="#0F172A">2. AF_UNIX UDP JSON (flight_ms)</text>

  <!-- STEP 3: LSTM Inference -->
  <rect x="482" y="122" width="10" height="34" fill="#C4B5FD" stroke="#7C3AED" stroke-width="1"/>
  <line x1="350" y1="126" x2="480" y2="126" stroke="#0F172A" stroke-width="1.6" marker-end="url(#sq-arr)"/>
  <text x="415" y="120" text-anchor="middle" font-size="8.8" fill="#0F172A">3. predict_risk(30x4) [~3.9 ms]</text>

  <line x1="482" y1="150" x2="352" y2="150" stroke="#0284C7" stroke-width="1.5" stroke-dasharray="5,3" marker-end="url(#sq-arr-ret)"/>
  <text x="415" y="145" text-anchor="middle" font-size="8.6" fill="#0369A1">risk_score [0.000 - 1.000]</text>

  <!-- STEP 4: PPO Decision -->
  <rect x="617" y="172" width="10" height="34" fill="#C4B5FD" stroke="#7C3AED" stroke-width="1"/>
  <line x1="350" y1="176" x2="615" y2="176" stroke="#0F172A" stroke-width="1.6" marker-end="url(#sq-arr)"/>
  <text x="482" y="170" text-anchor="middle" font-size="8.8" fill="#0F172A">4. decide_action([risk, ema, streak/5, 0.5]) [&lt;0.2 ms]</text>

  <line x1="617" y1="200" x2="352" y2="200" stroke="#0284C7" stroke-width="1.5" stroke-dasharray="5,3" marker-end="url(#sq-arr-ret)"/>
  <text x="482" y="195" text-anchor="middle" font-size="8.6" fill="#0369A1">action_id, action_name</text>

  <!-- ALT FRAGMENT -->
  <rect x="24" y="218" width="896" height="282" rx="5" fill="none" stroke="#475569" stroke-width="1.6"/>
  <polygon points="24,218 76,218 76,232 66,240 24,240" fill="#E2E8F0" stroke="#475569" stroke-width="1.2"/>
  <text x="46" y="233" text-anchor="middle" font-size="9.5" font-weight="800" fill="#0F172A">alt</text>

  <!-- BRANCH 1: Legitimate User (ALLOW) -->
  <text x="86" y="234" font-size="9.2" font-weight="700" fill="#15803D">[Yetkili Kullanıcı: risk &lt; 0.60 (Örn. 10.5s düşünme molası sonrası Risk = 0.042)]</text>
  <line x1="350" y1="256" x2="874" y2="256" stroke="#16A34A" stroke-width="1.6" marker-end="url(#sq-arr)"/>
  <text x="612" y="250" text-anchor="middle" font-size="8.8" fill="#15803D">5a. log_event(ALLOW, Rule 100200, Level 3) — Oturum kesintisiz devam eder</text>

  <!-- DIVIDER 1 -->
  <line x1="24" y1="274" x2="920" y2="274" stroke="#64748B" stroke-width="1.2" stroke-dasharray="6,4"/>

  <!-- BRANCH 2: Suspicious / Streak < 3 -->
  <text x="38" y="291" font-size="9.2" font-weight="700" fill="#B45309">[Şüpheli Sapma: risk &gt;= 0.60 &amp;&amp; streak &lt; 3 (False-Positive Koruması)]</text>
  <line x1="350" y1="312" x2="874" y2="312" stroke="#D97706" stroke-width="1.6" marker-end="url(#sq-arr)"/>
  <text x="612" y="306" text-anchor="middle" font-size="8.8" fill="#B45309">5b. log_event(AUDIT_INCREASE / RATE_LIMIT, Rule 100201, Level 8, MITRE T1078)</text>

  <!-- DIVIDER 2 -->
  <line x1="24" y1="330" x2="920" y2="330" stroke="#DC2626" stroke-width="1.4" stroke-dasharray="6,4"/>

  <!-- BRANCH 3: Confirmed Insider Threat (Streak >= 3) -->
  <text x="38" y="347" font-size="9.2" font-weight="700" fill="#B91C1C">[Doğrulanmış İç Tehdit: risk &gt;= 0.80 &amp;&amp; streak &gt;= 3 (Ölçülen Toplam SLA: 4.94 - 47.05 ms &lt; 500 ms)]</text>

  <rect x="748" y="362" width="10" height="72" fill="#FECACA" stroke="#DC2626" stroke-width="1"/>
  <line x1="350" y1="368" x2="746" y2="368" stroke="#DC2626" stroke-width="1.8" marker-end="url(#sq-arr-red)"/>
  <text x="548" y="362" text-anchor="middle" font-size="8.8" font-weight="700" fill="#B91C1C">5c. terminate_session(sess_user_PID) -&gt; os.kill(PID, SIGKILL)</text>

  <line x1="748" y1="392" x2="210" y2="392" stroke="#DC2626" stroke-width="1.6" stroke-dasharray="4,2" marker-end="url(#sq-arr-red)"/>
  <text x="480" y="386" text-anchor="middle" font-size="8.6" fill="#991B1B">SIGKILL -&gt; PR_SET_PDEATHSIG anında /bin/bash'ı sonlandırır</text>

  <line x1="198" y1="412" x2="71" y2="412" stroke="#DC2626" stroke-width="1.6" stroke-dasharray="4,2" marker-end="url(#sq-arr-red)"/>
  <text x="134" y="407" text-anchor="middle" font-size="8.4" font-weight="700" fill="#991B1B">Connection closed.</text>

  <line x1="350" y1="434" x2="746" y2="434" stroke="#991B1B" stroke-width="1.8" marker-end="url(#sq-arr-red)"/>
  <text x="548" y="428" text-anchor="middle" font-size="8.8" font-weight="700" fill="#7F1D1D">5d. [Tekrarlı İhlal &amp;&amp; IP != Whitelist] block_ip(src_ip) -&gt; iptables DROP (TTL=15m)</text>

  <rect x="871" y="456" width="10" height="32" fill="#FDE68A" stroke="#D97706" stroke-width="1"/>
  <line x1="350" y1="468" x2="869" y2="468" stroke="#D97706" stroke-width="1.8" marker-end="url(#sq-arr)"/>
  <text x="610" y="462" text-anchor="middle" font-size="8.8" font-weight="700" fill="#92400E">6. alerts.json -&gt; Wazuh Rule 100202 (Lv.12) / Rule 100203 (Lv.14, MITRE T1078 + T1021.004)</text>
</svg>"""


SVG_STATE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 470" width="920" height="470" font-family="Segoe UI, Arial, sans-serif">
  <defs>
    <marker id="st-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>
    </marker>
    <marker id="st-arr-red" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#DC2626"/>
    </marker>
    <marker id="st-arr-green" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#16A34A"/>
    </marker>
  </defs>

  <rect width="920" height="470" fill="#FFFFFF" rx="8"/>

  <!-- Initial Pseudostate -->
  <circle cx="48" cy="115" r="11" fill="#0F172A"/>
  <line x1="59" y1="115" x2="108" y2="115" stroke="#0F172A" stroke-width="1.8" marker-end="url(#st-arr)"/>
  <text x="84" y="103" text-anchor="middle" font-size="8.5" fill="#334155">SSH Girişi</text>

  <!-- STATE 0: BUFFERING -->
  <rect x="110" y="75" width="150" height="80" rx="12" fill="#F1F5F9" stroke="#475569" stroke-width="2"/>
  <line x1="110" y1="103" x2="260" y2="103" stroke="#94A3B8" stroke-width="1.2"/>
  <text x="185" y="94" text-anchor="middle" font-size="11" font-weight="800" fill="#0F172A">BUFFERING</text>
  <text x="185" y="120" text-anchor="middle" font-size="9" fill="#334155">entry / SessionBuffer()</text>
  <text x="185" y="135" text-anchor="middle" font-size="9" fill="#334155">do / tuş topla (&lt; 8 tuş)</text>
  <text x="185" y="148" text-anchor="middle" font-size="8.3" fill="#64748B">pause &gt;2000ms -&gt; 1200ms</text>

  <!-- Arrow BUFFERING -> ALLOW -->
  <line x1="260" y1="115" x2="348" y2="115" stroke="#16A34A" stroke-width="2" marker-end="url(#st-arr-green)"/>
  <text x="304" y="106" text-anchor="middle" font-size="8.6" font-weight="700" fill="#15803D">[keys &gt;= 8]</text>

  <!-- STATE 1: ALLOW (Action 0) -->
  <rect x="350" y="72" width="188" height="86" rx="12" fill="#ECFDF5" stroke="#16A34A" stroke-width="2.2"/>
  <line x1="350" y1="100" x2="538" y2="100" stroke="#86EFAC" stroke-width="1.2"/>
  <text x="444" y="91" text-anchor="middle" font-size="11.2" font-weight="800" fill="#14532D">0: ALLOW (Normal)</text>
  <text x="444" y="117" text-anchor="middle" font-size="9" fill="#166534">entry / streak = 0</text>
  <text x="444" y="132" text-anchor="middle" font-size="9" fill="#166534">do / Wazuh Rule 100200 (Lv.3)</text>
  <text x="444" y="147" text-anchor="middle" font-size="8.6" fill="#15803D">Şeffaf /bin/bash kesintisiz</text>

  <!-- Self loop on ALLOW -->
  <path d="M 412 72 C 412 32, 476 32, 476 70" fill="none" stroke="#16A34A" stroke-width="1.6" marker-end="url(#st-arr-green)"/>
  <text x="444" y="28" text-anchor="middle" font-size="8.6" font-weight="600" fill="#15803D">[risk &lt; 0.60 &amp;&amp; ema &lt; 0.55]</text>

  <!-- STATE 2: AUDIT_INCREASE (Action 1) -->
  <rect x="655" y="72" width="225" height="86" rx="12" fill="#FEFCE8" stroke="#CA8A04" stroke-width="2.2"/>
  <line x1="655" y1="100" x2="880" y2="100" stroke="#FDE047" stroke-width="1.2"/>
  <text x="767" y="91" text-anchor="middle" font-size="11.2" font-weight="800" fill="#713F12">1: AUDIT_INCREASE</text>
  <text x="767" y="117" text-anchor="middle" font-size="9" fill="#854D0E">do / Wazuh Rule 100201 (Lv.8)</text>
  <text x="767" y="132" text-anchor="middle" font-size="9" fill="#854D0E">do / MITRE T1078 etiketle</text>
  <text x="767" y="147" text-anchor="middle" font-size="8.6" fill="#A16207">Oturum KESİLMEZ (sarı uyarı)</text>

  <!-- Arrows ALLOW <-> AUDIT_INCREASE -->
  <line x1="538" y1="102" x2="653" y2="102" stroke="#CA8A04" stroke-width="1.8" marker-end="url(#st-arr)"/>
  <text x="596" y="94" text-anchor="middle" font-size="8.4" font-weight="700" fill="#854D0E">[risk &gt;= 0.60]</text>
  <line x1="655" y1="130" x2="540" y2="130" stroke="#16A34A" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#st-arr-green)"/>
  <text x="596" y="144" text-anchor="middle" font-size="8.3" fill="#15803D">[risk &lt; 0.55]</text>

  <!-- STATE 3: RATE_LIMIT (Action 2) -->
  <rect x="655" y="220" width="225" height="90" rx="12" fill="#FFF7ED" stroke="#EA580C" stroke-width="2.2"/>
  <line x1="655" y1="248" x2="880" y2="248" stroke="#FDBA74" stroke-width="1.2"/>
  <text x="767" y="239" text-anchor="middle" font-size="11.2" font-weight="800" fill="#7C2D12">2: RATE_LIMIT</text>
  <text x="767" y="265" text-anchor="middle" font-size="9" fill="#9A3412">do / streak++ (1 veya 2)</text>
  <text x="767" y="280" text-anchor="middle" font-size="9" fill="#9A3412">do / Güvenlik Tavanı: action &lt;= 2</text>
  <text x="767" y="295" text-anchor="middle" font-size="8.6" fill="#C2410C">İzole mola oturumu öldüremez!</text>

  <!-- Arrow AUDIT -> RATE_LIMIT -->
  <line x1="767" y1="158" x2="767" y2="218" stroke="#EA580C" stroke-width="2" marker-end="url(#st-arr)"/>
  <text x="836" y="192" text-anchor="middle" font-size="8.4" font-weight="700" fill="#C2410C">[risk &gt;= 0.75 &amp;&amp; streak &lt; 3]</text>

  <!-- Arrow RATE_LIMIT back to ALLOW -->
  <path d="M 655 250 L 444 250 L 444 160" fill="none" stroke="#16A34A" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#st-arr-green)"/>
  <text x="548" y="242" text-anchor="middle" font-size="8.5" fill="#15803D">[Ritim normale döndü: risk &lt; 0.55, streak azalır]</text>

  <!-- STATE 4: TERMINATE_SESSION (Action 3) -->
  <rect x="335" y="346" width="248" height="96" rx="12" fill="#FEF2F2" stroke="#DC2626" stroke-width="2.4"/>
  <line x1="335" y1="374" x2="583" y2="374" stroke="#FCA5A5" stroke-width="1.2"/>
  <text x="459" y="365" text-anchor="middle" font-size="11.2" font-weight="800" fill="#7F1D1D">3: TERMINATE_SESSION</text>
  <text x="459" y="391" text-anchor="middle" font-size="9" fill="#991B1B">entry / os.kill(PID, SIGKILL)</text>
  <text x="459" y="406" text-anchor="middle" font-size="9" fill="#991B1B">do / terminated_sessions.add(sid)</text>
  <text x="459" y="421" text-anchor="middle" font-size="9" fill="#991B1B">do / Wazuh Rule 100202 (Lv.12)</text>
  <text x="459" y="435" text-anchor="middle" font-size="8.4" fill="#B91C1C">Kardeş SSH oturumu korunur</text>

  <!-- Arrow RATE_LIMIT -> TERMINATE_SESSION -->
  <path d="M 767 310 L 767 394 L 585 394" fill="none" stroke="#DC2626" stroke-width="2.2" marker-end="url(#st-arr-red)"/>
  <text x="688" y="384" text-anchor="middle" font-size="8.6" font-weight="800" fill="#B91C1C">[risk &gt;= 0.80 &amp;&amp; streak &gt;= 3]</text>

  <!-- STATE 5: ISOLATE_IP (Action 4) -->
  <rect x="36" y="346" width="222" height="96" rx="12" fill="#450A0A" stroke="#7F1D1D" stroke-width="2.4"/>
  <line x1="36" y1="374" x2="258" y2="374" stroke="#991B1B" stroke-width="1.2"/>
  <text x="147" y="365" text-anchor="middle" font-size="11.2" font-weight="800" fill="#FFFFFF">4: ISOLATE_IP (Karantina)</text>
  <text x="147" y="391" text-anchor="middle" font-size="9" fill="#FECACA">entry / iptables INSIDER_DEFENSE DROP</text>
  <text x="147" y="406" text-anchor="middle" font-size="9" fill="#FECACA">do / Wazuh Rule 100203 (Lv.14)</text>
  <text x="147" y="421" text-anchor="middle" font-size="9" fill="#FECACA">do / Timer(TTL=15m) -&gt; auto unblock</text>
  <text x="147" y="435" text-anchor="middle" font-size="8.4" fill="#FCA5A5">whitelist_ips asla bloklanmaz</text>

  <!-- Arrow TERMINATE -> ISOLATE_IP -->
  <line x1="335" y1="394" x2="260" y2="394" stroke="#7F1D1D" stroke-width="2.2" marker-end="url(#st-arr-red)"/>
  <text x="297" y="378" text-anchor="middle" font-size="8.2" font-weight="700" fill="#7F1D1D">[offenses &gt;= 2</text>
  <text x="297" y="389" text-anchor="middle" font-size="8.2" font-weight="700" fill="#7F1D1D">|| streak &gt;= 4]</text>

  <!-- Final State -->
  <circle cx="147" cy="264" r="12" fill="none" stroke="#0F172A" stroke-width="2"/>
  <circle cx="147" cy="264" r="7" fill="#0F172A"/>
  <line x1="147" y1="346" x2="147" y2="278" stroke="#475569" stroke-width="1.6" marker-end="url(#st-arr)"/>
  <text x="210" y="314" text-anchor="middle" font-size="8.4" fill="#475569">[TTL doldu / unblock]</text>
</svg>"""


SVG_DEPLOYMENT = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 500" width="940" height="500" font-family="Segoe UI, Arial, sans-serif">
  <defs>
    <marker id="dp-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0284C7"/>
    </marker>
    <marker id="dp-arr-red" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#DC2626"/>
    </marker>
  </defs>

  <rect width="940" height="500" fill="#FFFFFF" rx="8"/>

  <!-- NODE 1: Remote SSH Clients (Top Left 3D Node) -->
  <g>
    <polygon points="18,32 30,20 226,20 214,32" fill="#BAE6FD" stroke="#0284C7" stroke-width="1.6"/>
    <polygon points="214,32 226,20 226,220 214,232" fill="#7DD3FC" stroke="#0284C7" stroke-width="1.6"/>
    <rect x="18" y="32" width="196" height="200" fill="#F0F9FF" stroke="#0284C7" stroke-width="1.8"/>
    <text x="116" y="52" text-anchor="middle" font-size="9" fill="#0369A1" font-style="italic">&lt;&lt;device&gt;&gt;</text>
    <text x="116" y="68" text-anchor="middle" font-size="11.5" font-weight="800" fill="#0F172A">Uzak SSH İstemcileri</text>

    <rect x="32" y="84" width="168" height="56" rx="5" fill="#DCFCE7" stroke="#16A34A" stroke-width="1.5"/>
    <text x="116" y="104" text-anchor="middle" font-size="10" font-weight="700" fill="#14532D">Yetkili Yönetici (PC)</text>
    <text x="116" y="120" text-anchor="middle" font-size="8.8" fill="#166534">OpenSSH / PowerShell</text>
    <text x="116" y="133" text-anchor="middle" font-size="8.4" fill="#15803D">Whitelist / Tailscale IP</text>

    <rect x="32" y="154" width="168" height="62" rx="5" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.5"/>
    <text x="116" y="174" text-anchor="middle" font-size="10" font-weight="700" fill="#7F1D1D">İç Tehdit / Saldırgan</text>
    <text x="116" y="190" text-anchor="middle" font-size="8.8" fill="#991B1B">Çalınmış Kimlik Bilgisi</text>
    <text x="116" y="204" text-anchor="middle" font-size="8.4" fill="#B91C1C">Farklı Ritim / Bot Enjeksiyonu</text>
  </g>

  <!-- NODE 2: Hybrid Training Environment (Bottom Left 3D Node) -->
  <g>
    <polygon points="18,284 30,272 226,272 214,284" fill="#DDD6FE" stroke="#7C3AED" stroke-width="1.6"/>
    <polygon points="214,284 226,272 226,466 214,478" fill="#C4B5FD" stroke="#7C3AED" stroke-width="1.6"/>
    <rect x="18" y="284" width="196" height="194" fill="#F5F3FF" stroke="#7C3AED" stroke-width="1.8"/>
    <text x="116" y="304" text-anchor="middle" font-size="9" fill="#6D28D9" font-style="italic">&lt;&lt;executionEnvironment&gt;&gt;</text>
    <text x="116" y="320" text-anchor="middle" font-size="11.2" font-weight="800" fill="#0F172A">Hibrit Eğitim Ortamı</text>
    <text x="116" y="335" text-anchor="middle" font-size="9" fill="#5B21B6">RTX 2060 CUDA / Colab T4</text>

    <rect x="32" y="348" width="168" height="54" rx="5" fill="#FFFFFF" stroke="#7C3AED" stroke-width="1.4"/>
    <text x="116" y="366" text-anchor="middle" font-size="9.5" font-weight="700" fill="#0F172A">PyTorch 2.x + SB3 PPO</text>
    <text x="116" y="381" text-anchor="middle" font-size="8.5" fill="#475569">CMU (20.400) + enroll_user.py</text>
    <text x="116" y="394" text-anchor="middle" font-size="8.5" fill="#475569">lstm_anomaly_model.pt + .zip</text>

    <rect x="32" y="412" width="168" height="52" rx="5" fill="#EDE9FE" stroke="#6D28D9" stroke-width="1.4"/>
    <text x="116" y="430" text-anchor="middle" font-size="9.5" font-weight="700" fill="#4C1D95">export_edge_models.py</text>
    <text x="116" y="445" text-anchor="middle" font-size="8.5" fill="#5B21B6">edge_models.npz (231.5 KB)</text>
    <text x="116" y="458" text-anchor="middle" font-size="8.3" fill="#6D28D9">Hata: 2.24e-8 (Bit-Eşit)</text>
  </g>

  <!-- NODE 3: Target Linux Server / Cloud VPS (Large Main 3D Node) -->
  <g>
    <polygon points="292,32 308,16 922,16 906,32" fill="#E2E8F0" stroke="#0F172A" stroke-width="1.8"/>
    <polygon points="906,32 922,16 922,464 906,480" fill="#CBD5E1" stroke="#0F172A" stroke-width="1.8"/>
    <rect x="292" y="32" width="614" height="448" fill="#F8FAFC" stroke="#0F172A" stroke-width="2"/>
    <text x="599" y="52" text-anchor="middle" font-size="9.5" fill="#475569" font-style="italic">&lt;&lt;device / server&gt;&gt;</text>
    <text x="599" y="70" text-anchor="middle" font-size="13" font-weight="800" fill="#0F172A">Hedef Linux Sunucu / Bulut VPS (Ubuntu 24.04 / Debian)</text>

    <!-- Sub-node A: OpenSSH + forkpty C Hook -->
    <rect x="312" y="88" width="268" height="122" rx="6" fill="#FFFFFF" stroke="#0284C7" stroke-width="1.8"/>
    <text x="446" y="106" text-anchor="middle" font-size="9" fill="#0369A1" font-style="italic">&lt;&lt;executionEnvironment&gt;&gt;</text>
    <text x="446" y="122" text-anchor="middle" font-size="11" font-weight="800" fill="#0F172A">OpenSSH Server (sshd :22)</text>
    <text x="446" y="140" text-anchor="middle" font-size="9" fill="#334155">/etc/profile.d/insider_defense_hook.sh</text>
    <text x="446" y="156" text-anchor="middle" font-size="9" font-weight="700" fill="#0369A1">/usr/local/libexec/.../keystroke_collector</text>
    <text x="446" y="172" text-anchor="middle" font-size="8.8" fill="#475569">forkpty() -&gt; /bin/bash -i (Şeffaf Kabuk)</text>
    <text x="446" y="188" text-anchor="middle" font-size="8.6" fill="#475569">Çok Kullanıcılı: ardaozcan, tester1, tester2</text>

    <!-- Sub-node B: systemd Defense Daemon -->
    <rect x="312" y="242" width="268" height="148" rx="6" fill="#F5F3FF" stroke="#7C3AED" stroke-width="2"/>
    <text x="446" y="260" text-anchor="middle" font-size="9" fill="#6D28D9" font-style="italic">&lt;&lt;systemd service / cgroups v2&gt;&gt;</text>
    <text x="446" y="276" text-anchor="middle" font-size="11" font-weight="800" fill="#0F172A">insider-defense.service</text>
    <text x="446" y="294" text-anchor="middle" font-size="9" font-weight="700" fill="#059669">RAM: 19.7 - 24.9 MB | CPUQuota=5%</text>
    <text x="446" y="310" text-anchor="middle" font-size="9" fill="#334155">Zero-PyTorch Edge NumPy (LSTM + PPO)</text>
    <text x="446" y="326" text-anchor="middle" font-size="9" fill="#334155">checkpoints/profiles/&lt;user&gt;.npz (Hot-Reload)</text>
    <text x="446" y="342" text-anchor="middle" font-size="8.8" fill="#475569">Restart=always (3 sn otomatik kurtarma)</text>
    <text x="446" y="358" text-anchor="middle" font-size="8.8" fill="#475569">CLI: /usr/local/bin/insider-defense</text>
    <text x="446" y="374" text-anchor="middle" font-size="8.6" fill="#6D28D9">install.sh Tek Satır Kurulum</text>

    <!-- Sub-node C: Kernel Netfilter & auditd -->
    <rect x="612" y="88" width="274" height="146" rx="6" fill="#FEF2F2" stroke="#DC2626" stroke-width="1.8"/>
    <text x="749" y="106" text-anchor="middle" font-size="9" fill="#B91C1C" font-style="italic">&lt;&lt;Linux Kernel / Netfilter&gt;&gt;</text>
    <text x="749" y="122" text-anchor="middle" font-size="11" font-weight="800" fill="#7F1D1D">Çekirdek Güvenlik Katmanı</text>
    <text x="749" y="142" text-anchor="middle" font-size="9.2" font-weight="700" fill="#991B1B">iptables Chain: INSIDER_DEFENSE</text>
    <text x="749" y="158" text-anchor="middle" font-size="8.8" fill="#475569">DROP Kuralı + Whitelist + TTL (15 dk)</text>
    <text x="749" y="176" text-anchor="middle" font-size="9.2" font-weight="700" fill="#991B1B">Linux auditd (7 Çekirdek Kuralı)</text>
    <text x="749" y="192" text-anchor="middle" font-size="8.8" fill="#475569">/etc/passwd, /etc/shadow, sshd_config</text>
    <text x="749" y="208" text-anchor="middle" font-size="8.8" fill="#475569">key="insider_defense" (ausearch)</text>

    <!-- Sub-node D: Wazuh SIEM Manager -->
    <rect x="612" y="264" width="274" height="126" rx="6" fill="#FFFBEB" stroke="#D97706" stroke-width="1.8"/>
    <text x="749" y="282" text-anchor="middle" font-size="9" fill="#B45309" font-style="italic">&lt;&lt;SIEM Manager 4.14.11&gt;&gt;</text>
    <text x="749" y="298" text-anchor="middle" font-size="11" font-weight="800" fill="#78350F">wazuh-manager.service</text>
    <text x="749" y="316" text-anchor="middle" font-size="9" fill="#475569">logcollector -&gt; /var/log/insider_defense/alerts.json</text>
    <text x="749" y="332" text-anchor="middle" font-size="9" font-weight="700" fill="#92400E">insider_defense_rules.xml (100200-100203)</text>
    <text x="749" y="348" text-anchor="middle" font-size="8.8" fill="#475569">MITRE ATT&amp;CK: T1078 / T1078.003 / T1021.004</text>
    <text x="749" y="364" text-anchor="middle" font-size="8.8" fill="#475569">Çıktı: /var/ossec/logs/alerts/alerts.json</text>

    <!-- Storage bar at bottom of VPS -->
    <rect x="312" y="408" width="574" height="54" rx="6" fill="#FFFFFF" stroke="#64748B" stroke-width="1.5"/>
    <text x="599" y="427" text-anchor="middle" font-size="9.5" font-weight="800" fill="#0F172A">Kalıcı Dosya &amp; Log Deposu (/opt/insider-defense &amp; /var/log/insider_defense)</text>
    <text x="599" y="446" text-anchor="middle" font-size="8.8" fill="#475569">config.yaml | data/enrollment_&lt;user&gt;.json | checkpoints/profiles/*.npz | alerts.json | pytest (8/8 PASSED)</text>

    <!-- Internal links inside Server -->
    <line x1="446" y1="210" x2="446" y2="240" stroke="#0284C7" stroke-width="2" marker-end="url(#dp-arr)"/>
    <text x="520" y="230" text-anchor="middle" font-size="8.5" font-weight="700" fill="#0369A1">AF_UNIX /var/run/insider_sensor.sock</text>

    <path d="M 580 250 L 749 250 L 749 236" fill="none" stroke="#DC2626" stroke-width="1.8" marker-end="url(#dp-arr-red)"/>
    <rect x="615" y="241" width="110" height="16" rx="3" fill="#FEF2F2" stroke="#FECACA" stroke-width="0.9"/>
    <text x="670" y="252" text-anchor="middle" font-size="8.2" font-weight="700" fill="#B91C1C">SIGKILL / iptables</text>

    <line x1="580" y1="330" x2="610" y2="330" stroke="#D97706" stroke-width="1.8" marker-end="url(#dp-arr)"/>
  </g>

  <!-- External Connections to Server -->
  <line x1="226" y1="140" x2="310" y2="140" stroke="#0284C7" stroke-width="2.2" marker-end="url(#dp-arr)"/>
  <text x="260" y="130" text-anchor="middle" font-size="8.8" font-weight="700" fill="#0369A1">SSH (TCP/22)</text>
  <text x="260" y="154" text-anchor="middle" font-size="8" fill="#475569">NAT / WAN</text>

  <line x1="226" y1="360" x2="310" y2="340" stroke="#7C3AED" stroke-width="1.8" stroke-dasharray="5,3" marker-end="url(#dp-arr)"/>
  <text x="260" y="335" text-anchor="middle" font-size="8.3" font-weight="700" fill="#6D28D9">.npz Dağıtım</text>
  <text x="260" y="366" text-anchor="middle" font-size="8" fill="#6D28D9">(Git / HTTPS)</text>
</svg>"""


# Write standalone vector SVGs into docs/uml/ for reuse in the final BAIBU thesis!
UML_FILES = {
    "uml1_use_case.svg": SVG_USE_CASE,
    "uml2_component.svg": SVG_COMPONENT,
    "uml3_class.svg": SVG_CLASS,
    "uml4_sequence.svg": SVG_SEQUENCE,
    "uml5_state_machine.svg": SVG_STATE,
    "uml6_deployment.svg": SVG_DEPLOYMENT,
}
for fname, svg_text in UML_FILES.items():
    with open(os.path.join(UML_DIR, fname), "w", encoding="utf-8") as f:
        f.write(svg_text)


# ==============================================================================
# ASSEMBLE 16-PAGE SOFTWARE DESIGN DOCUMENT (ASSIGNMENT 3 — FINAL EXAM GRADE)
# ==============================================================================

HTML_DOC = f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8">
  <title>Selçuk Arda Özcan - Bitirme Projesi 3. Teslim (Yazılım Tasarımı Dokümanı &amp; UML)</title>
  <style>
    @page {{
      size: A4 portrait;
      margin: 13mm 15mm 13mm 15mm;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      color: #1E293B;
      background: #FFFFFF;
      font-size: 9.4pt;
      line-height: 1.42;
    }}

    .page {{
      page-break-after: always;
      position: relative;
      height: 270mm;
      max-height: 270mm;
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }}
    .page:last-child {{ page-break-after: avoid; }}

    .doc-header {{
      margin-bottom: 12px;
      padding-bottom: 8px;
      border-bottom: 3px solid #0284C7;
    }}
    .doc-title {{
      font-size: 16pt;
      font-weight: 800;
      color: #0F172A;
      line-height: 1.24;
      margin-bottom: 6px;
    }}
    .doc-subtitle {{
      font-size: 10.8pt;
      color: #0284C7;
      font-weight: 700;
    }}

    .meta-box {{
      background: #F8FAFC;
      border: 1px solid #E2E8F0;
      border-radius: 6px;
      padding: 9px 13px;
      margin-bottom: 11px;
      display: grid;
      grid-template-columns: 145px 1fr;
      row-gap: 4px;
      font-size: 9.2pt;
    }}
    .meta-label {{ font-weight: 700; color: #475569; }}
    .meta-value {{ color: #0F172A; }}
    .meta-value a {{ color: #0284C7; text-decoration: none; font-weight: 600; }}

    .section-banner {{
      background: linear-gradient(90deg, #0F172A 0%, #0369A1 100%);
      color: #FFFFFF;
      padding: 6px 12px;
      border-radius: 6px;
      font-size: 10.8pt;
      font-weight: 800;
      margin-bottom: 8px;
      letter-spacing: 0.2px;
      flex-shrink: 0;
    }}

    h2 {{
      font-size: 11pt;
      font-weight: 800;
      color: #0F172A;
      margin-top: 7px;
      margin-bottom: 4px;
      border-left: 4px solid #0284C7;
      padding-left: 8px;
      flex-shrink: 0;
    }}
    h3 {{
      font-size: 9.8pt;
      font-weight: 700;
      color: #1E293B;
      margin-top: 6px;
      margin-bottom: 3px;
    }}
    p {{
      color: #334155;
      margin-bottom: 5px;
      text-align: justify;
      font-size: 9.1pt;
    }}
    ul {{
      margin-left: 16px;
      margin-bottom: 6px;
      color: #334155;
      font-size: 8.9pt;
    }}
    li {{ margin-bottom: 2.5px; }}

    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 5px 0 7px 0;
      font-size: 8.3pt;
      flex-shrink: 0;
    }}
    th {{
      background: #0F172A;
      color: #FFFFFF;
      text-align: left;
      padding: 4.5px 6.5px;
      font-weight: 700;
    }}
    td {{
      border: 1px solid #CBD5E1;
      padding: 4px 6.5px;
      color: #1E293B;
      vertical-align: top;
    }}
    tr:nth-child(even) td {{ background: #F8FAFC; }}

    .callout {{
      background: #F0F9FF;
      border: 1px solid #BAE6FD;
      border-left: 4px solid #0284C7;
      border-radius: 5px;
      padding: 8px 11px;
      margin: 7px 0 9px 0;
      font-size: 9pt;
    }}
    .callout strong {{ color: #0369A1; }}

    .badge {{
      display: inline-block;
      background: #E0F2FE;
      color: #0369A1;
      font-size: 7.9pt;
      font-weight: 700;
      padding: 1px 5px;
      border-radius: 4px;
      margin-right: 4px;
    }}
    .badge-ok {{
      display: inline-block;
      background: #DCFCE7;
      color: #15803D;
      font-size: 7.8pt;
      font-weight: 700;
      padding: 1px 5px;
      border-radius: 4px;
    }}

    .screen-container {{
      margin: 6px 0 8px 0;
      background: #0B0F19;
      border: 1px solid #CBD5E1;
      border-radius: 7px;
      overflow: hidden;
      box-shadow: 0 3px 10px rgba(0,0,0,0.07);
      text-align: center;
    }}
    .screen-img {{
      width: 100%;
      height: auto;
      display: block;
    }}
    .uml-box {{
      margin: 6px 0 8px 0;
      background: #FFFFFF;
      border: 1.5px solid #CBD5E1;
      border-radius: 7px;
      padding: 6px 6px 0 6px;
      box-shadow: 0 3px 10px rgba(0,0,0,0.05);
      text-align: center;
      flex-shrink: 0;
      overflow: hidden;
    }}
    .uml-box svg {{
      display: block;
      width: 100%;
      height: auto;
    }}
    .screen-caption {{
      background: #F1F5F9;
      color: #334155;
      font-size: 8.2pt;
      font-weight: 600;
      padding: 5px 9px;
      border-top: 1px solid #E2E8F0;
      text-align: left;
    }}
    .uml-box .screen-caption {{
      margin: 4px -6px 0 -6px;
    }}

    .bench-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 7px;
      margin: 5px 0 7px 0;
      flex-shrink: 0;
    }}
    .bench-card {{
      border: 1px solid #CBD5E1;
      border-radius: 6px;
      overflow: hidden;
      background: #FFFFFF;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}
    .bench-card img {{
      width: 100%;
      height: 44mm;
      object-fit: contain;
      display: block;
      padding: 3px;
      background: #FFFFFF;
    }}
    .bench-cap {{
      background: #F8FAFC;
      font-size: 7.6pt;
      font-weight: 600;
      color: #334155;
      padding: 4px 6px;
      border-top: 1px solid #E2E8F0;
    }}

    .kpi-row {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 8px;
      margin: 6px 0 10px 0;
    }}
    .kpi {{
      background: #F8FAFC;
      border: 1px solid #CBD5E1;
      border-top: 3px solid #0284C7;
      border-radius: 6px;
      padding: 7px 8px;
      text-align: center;
    }}
    .kpi-val {{ font-size: 13pt; font-weight: 800; color: #0F172A; }}
    .kpi-lbl {{ font-size: 7.8pt; color: #475569; font-weight: 600; }}

    code {{
      font-family: Consolas, "Courier New", monospace;
      background: #F1F5F9;
      padding: 1px 4px;
      border-radius: 3px;
      font-size: 8.5pt;
      color: #0F172A;
    }}

    .compact-table {{
      font-size: 7.8pt;
      line-height: 1.32;
      margin: 4px 0 6px 0;
    }}
    .compact-table th {{ padding: 3.5px 5.5px; }}
    .compact-table td {{ padding: 3px 5.5px; }}

    .doc-footer {{
      margin-top: auto;
      padding-top: 6px;
      border-top: 1px solid #CBD5E1;
      display: flex;
      justify-content: space-between;
      font-size: 8pt;
      color: #64748B;
      flex-shrink: 0;
    }}
  </style>
</head>
<body>

  <!-- ================= SAYFA 1: KAPAK & YÖNETİCİ ÖZETİ ================= -->
  <div class="page">
    <div class="doc-header">
      <div style="font-size: 9.2pt; font-weight: 700; color: #475569; margin-bottom: 4px;">
        BOLU ABANT İZZET BAYSAL ÜNİVERSİTESİ — MÜHENDİSLİK FAKÜLTESİ — BİLGİSAYAR MÜHENDİSLİĞİ BÖLÜMÜ
      </div>
      <div class="doc-title">Sunucu Güvenliğinde İç Tehditlerin Biyometrik Analiz ile Tespiti ve Otonom Müdahale Mimarisi</div>
      <div class="doc-subtitle">Bitirme Projesi 3. Teslim (Final Dokümanı): Kapsamlı Yazılım Tasarımı Dokümanı (SDD), Güncellenmiş Gereksinimler, Arayüzler ve UML 2.5 Diyagramları</div>
    </div>

    <div class="meta-box">
      <div class="meta-label">Proje Ekibi:</div>
      <div class="meta-value"><strong>Selçuk Arda Özcan</strong> (selcukardaozcan@hotmail.com)</div>
      <div class="meta-label">Proje Danışmanı:</div>
      <div class="meta-value">Doç. Dr. İsmail Hakkı Parlak (ismail.parlak@ibu.edu.tr)</div>
      <div class="meta-label">Açık Kaynak Depo:</div>
      <div class="meta-value"><a href="https://github.com/selcukardaozcan/Insider-Threat-Biometric-Defense">https://github.com/selcukardaozcan/Insider-Threat-Biometric-Defense</a></div>
      <div class="meta-label">Lisans Tipi:</div>
      <div class="meta-value">Açık Kaynak (MIT Lisansı)</div>
      <div class="meta-label">Teslim Tarihi:</div>
      <div class="meta-value">11 Ocak 2027 (Final Teslimi — Sürüm 3.0)</div>
    </div>

    <div class="kpi-row">
      <div class="kpi"><div class="kpi-val">0.9898</div><div class="kpi-lbl">Canlı Profil ROC-AUC</div></div>
      <div class="kpi"><div class="kpi-val">4.11 ms</div><div class="kpi-lbl">Edge Çıkarım (&lt;500ms SLA)</div></div>
      <div class="kpi"><div class="kpi-val">19.7 MB</div><div class="kpi-lbl">Daemon RAM (&lt;512 MB)</div></div>
      <div class="kpi"><div class="kpi-val">8 / 8</div><div class="kpi-lbl">Otomatik Pytest Başarısı</div></div>
    </div>

    <h2>Doküman Kapsamı ve İçindekiler</h2>
    <table>
      <thead><tr><th style="width:14%;">Bölüm</th><th style="width:66%;">İçerik Özeti</th><th style="width:20%;">Sayfa Aralığı</th></tr></thead>
      <tbody>
        <tr><td><strong>Bölüm 1</strong></td><td>Güncellenmiş 1. Teslim: Proje Tanımı, Fonksiyonel / Fonksiyonel Olmayan Gereksinimler, Teknoloji Yığını ve Güncel İş Paketleri (WP1–WP6)</td><td>Sayfa 2 – 3</td></tr>
        <tr><td><strong>Bölüm 2</strong></td><td>Güncellenmiş 2. Teslim: SENTINEL-AI SOC Arayüz Tasarımları (6 Koyu Tema Ekranı ve Güncellenmiş İşlevsel Açıklamalar)</td><td>Sayfa 4 – 9</td></tr>
        <tr><td><strong>Bölüm 3</strong></td><td>Yazılım Tasarımı UML 2.5 Diyagramları: Use Case, Component, Class, Sequence, State Machine ve Deployment Diyagramları</td><td>Sayfa 10 – 15</td></tr>
        <tr><td><strong>Bölüm 4</strong></td><td>Canlı Ubuntu 24.04 Doğrulaması, 51 Gerçek İnsanlı CMU Kıyaslaması, Benchmark Grafikleri ve Sonuç</td><td>Sayfa 16</td></tr>
      </tbody>
    </table>

    <div class="callout">
      <strong>🔄 1. ve 2. Teslim Dokümanlarından Bu Yana Yapılan Mimari Güncellemeler (Revizyon Özeti):</strong>
      <ul style="margin-top:4px; margin-bottom:0;">
        <li><strong>Şeffaf <code>forkpty()</code> C Sensörü:</strong> Etkileşimli test modundan çıkarılıp gerçek <code>/bin/bash -i</code> kabuğunu sarmalayan, parola girişinde (<code>ECHO=0</code>) tuş maskeleyen, ok tuşlarını birleştiren ve <code>PR_SET_PDEATHSIG(SIGKILL)</code> destekli üretim sensörüne yükseltildi.</li>
        <li><strong>Zero-PyTorch Edge NumPy Motoru:</strong> 7/24 <code>systemd</code> daemon'ı standart PyTorch/SB3 ile <code>1020.1 MB</code> RAM tüketirken, ağırlıklar <code>231.5 KB</code> <code>.npz</code> paketine aktarılarak (PyTorch farkı <code>2.24e-8</code>) bellek <strong>19.7–24.9 MB</strong>'a (<strong>%97.6 tasarruf</strong>), <code>CPUQuota=5%</code> altında açılış <code>516 sn</code>'den <strong>12–17 sn</strong>'ye düşürüldü.</li>
        <li><strong>Çok Kullanıcılı Profil &amp; VPS Güvenliği:</strong> <code>checkpoints/profiles/&lt;user&gt;.npz</code> sıcak yükleme (hot-reload), kardeş SSH oturumlarını koruyan cerrahi PID sonlandırma, yönetici <code>whitelist_ips</code> koruması, otomatik TTL IP açma ve global <code>insider-defense</code> CLI + tek satır <code>install.sh</code> eklendi.</li>
        <li><strong>Canlı Wazuh 4.14.11 &amp; <code>auditd</code> Doğrulaması:</strong> Yerleşik Suricata kural 86600 JSON alan çakışması (<code>event_type</code> → <code>defense_event</code>) giderildi; özel <code>100200–100203</code> kuralları (MITRE <code>T1078</code>, <code>T1078.003</code>, <code>T1021.004</code>) ve 7 çekirdek <code>auditd</code> kuralı canlı doğrulandı.</li>
      </ul>
    </div>

    <div class="doc-footer">
      <span>Selçuk Arda Özcan — Bitirme Projesi 3. Teslim (Yazılım Tasarımı Dokümanı)</span>
      <span>Sayfa 1 / 16</span>
    </div>
  </div>

  <!-- ================= SAYFA 2: BÖLÜM 1 (GÜNCELLENMİŞ 1. ÖDEV - GEREKSİNİMLER) ================= -->
  <div class="page">
    <div class="section-banner">BÖLÜM 1 — GÜNCELLENMİŞ PROJE TANIMI, GEREKSİNİMLER VE MİMARİ ÖZET (1. ÖDEV REVİZYONU)</div>

    <h2>1.1 Proje Tanımı ve Problem Uzayı</h2>
    <p>
      Bu proje, Linux sunucu sistemlerine yönelik gerçekleştirilen ve geleneksel kural/imza tabanlı güvenlik duvarları tarafından yakalanamayan
      <strong>çalınmış kimlik bilgileriyle (insider threat — MITRE ATT&amp;CK T1078)</strong> yapılan SSH sızmalarını gerçek zamanlı olarak tespit etmek
      ve otonom biçimde durdurmak için tasarlanmış uç nokta siber savunma mimarisidir. Sistem, SSH üzerinden giriş yapan her kullanıcının
      tuş vuruşları arasındaki milisaniye hassasiyetli geçiş sürelerini (<em>flight time</em>), yazma hızını ve duraksama örüntülerini
      (<em>davranışsal biyometri</em>) şeffaf bir C <code>forkpty()</code> kancasıyla toplar.
    </p>
    <p>
      Literatürdeki <em>System-of-Systems</em> (Palmer vd., 2024) yaklaşımını temel alan iki aşamalı yapay zeka motorunda; ilk katmanda
      <strong>PyTorch 2-katmanlı LSTM</strong> modeli (üretimde Zero-PyTorch Edge NumPy motoruyla) her kullanıcıya özel <code>.npz</code> profilinden
      <code>[0.0, 1.0]</code> aralığında anlık anomali risk skoru üretir. İkinci katmanda ise <strong>Stable-Baselines3 PPO</strong> pekiştirmeli
      öğrenme ajanı, insan düşünme molası toleransı ve ardışık anomali serisi (<code>streak &gt;= 3</code>) güvenlik kalkanıyla 5 aşamalı otonom müdahale
      kararı (<code>ALLOW</code> → <code>AUDIT_INCREASE</code> → <code>RATE_LIMIT</code> → <code>TERMINATE_SESSION</code> → <code>ISOLATE_IP</code>) verir.
    </p>

    <h2>1.2 Güncellenmiş Fonksiyonel Gereksinimler (Functional Requirements)</h2>
    <ul>
      <li><strong>FR-1 (Şeffaf SSH Telemetri Toplama):</strong> Sistem, tüm Linux kullanıcılarının SSH oturumlarını <code>/etc/profile.d/insider_defense_hook.sh</code> ve <code>forkpty()</code> C sensörü üzerinden gerçek <code>/bin/bash</code> deneyimini bozmadan milisaniye hassasiyetinde (<code>CLOCK_MONOTONIC</code>) izleyebilmeli; parola istemlerinde (<code>ECHO=0</code>) tuş kodunu maskelemelidir.</li>
      <li><strong>FR-2 (Çok Kullanıcılı Gerçek Zamanlı Anomali Skorlama):</strong> Geliştirilen LSTM modeli, 30 tuşluk kayar pencere (<code>min_keys=8</code>) üzerinden her kullanıcıya ait <code>checkpoints/profiles/&lt;user&gt;.npz</code> profilini sıcak yükleyerek (hot-reload) gerçek zamanlı risk skoru ve EMA (üssel hareketli ortalama) üretebilmelidir.</li>
      <li><strong>FR-3 (Kademeli Otonom Müdahale ve Yanlış Pozitif Koruması):</strong> PPO savunma ajanı, doğal insan düşünme molalarını (<code>flight &gt; 2000 ms</code> → <code>1200 ms</code> tavan) tolere etmeli; yalnızca ardışık <code>streak &gt;= 3</code> doğrulanmış anomalide cerrahi PID <code>SIGKILL</code> ile kardeş SSH oturumlarını etkilemeden şüpheli oturumu kapatmalı, tekrarlı ihlalde <code>iptables INSIDER_DEFENSE</code> zincirine TTL süreli <code>DROP</code> kuralı eklemelidir.</li>
      <li><strong>FR-4 (Merkezi SIEM ve Çekirdek Denetim Entegrasyonu):</strong> Alınan tüm güvenlik kararları Suricata-çakışmasız JSON formatında (<code>/var/log/insider_defense/alerts.json</code>) Wazuh SIEM (özel kurallar <code>100200–100203</code>, MITRE ATT&amp;CK <code>T1078</code>/<code>T1021.004</code>) ve Linux <code>auditd</code> (7 çekirdek kuralı) ile kayıt altına alınmalıdır.</li>
      <li><strong>FR-5 (Yönetim CLI ve Güvenli Operasyon):</strong> Sistem yöneticisi; <code>insider-defense</code> global CLI ile servis başlatma (<code>serve</code>), durum izleme (<code>status</code>), 1 dakikalık kişisel profil kaydı (<code>enroll</code>), yönetici IP beyaz listesi (<code>whitelist</code>), IP engeli açma (<code>unblock</code>) ve kısıtlı test hesabı açma (<code>add-tester</code>) işlemlerini tek komutla yapabilmelidir.</li>
    </ul>

    <h2>1.3 Fonksiyonel Olmayan Gereksinimler (NFR) ve Canlı Doğrulama Tablosu</h2>
    <table>
      <thead>
        <tr><th style="width:18%;">NFR Kategorisi</th><th style="width:32%;">Hedeflenen Kısıt (1. Ödev)</th><th style="width:38%;">Canlı Ubuntu 24.04 Ölçüm Sonucu</th><th style="width:12%;">Durum</th></tr>
      </thead>
      <tbody>
        <tr><td><strong>Performans (SLA)</strong></td><td>Analiz + müdahale süresi <code>&lt; 500 ms</code></td><td>Edge çıkarım ort. <strong>4.11 ms</strong>; 355 canlı SSH olayında medyan <strong>47.05 ms</strong>, Wazuh 100203 <strong>4.94 ms</strong></td><td><span class="badge-ok">SAĞLANDI</span></td></tr>
        <tr><td><strong>İşlemci Verimliliği</strong></td><td>Arka plan servisi CPU <code>&le; %5</code></td><td><code>systemd cgroups v2</code> ile zorunlu <code>CPUQuota=5%</code> (<code>50 ms/s</code>) altında kararlı çalışma</td><td><span class="badge-ok">SAĞLANDI</span></td></tr>
        <tr><td><strong>Bellek Ayak İzi</strong></td><td>Sunucu bellek tüketimi <code>&lt; 512 MB</code></td><td>Zero-PyTorch Edge NumPy ile <strong>19.7 – 24.9 MB</strong> RSS (Standart PyTorch 1020 MB'tan %97.6 tasarruf)</td><td><span class="badge-ok">SAĞLANDI</span></td></tr>
        <tr><td><strong>Güvenilirlik (7/24)</strong></td><td>Kesintisiz çalışma &amp; otomatik kurtarma</td><td><code>systemd Restart=always</code>: <code>kill -9</code> sonrası <strong>3 sn</strong> içinde otomatik kurtarma, <strong>12 sn</strong> soket hazırlığı</td><td><span class="badge-ok">SAĞLANDI</span></td></tr>
        <tr><td><strong>Taşınabilirlik</strong></td><td>Ubuntu/Debian'da minimum eforla kurulum</td><td>Tek satır <code>install.sh</code> (<code>curl | sudo bash</code>) + global <code>/usr/local/bin/insider-defense</code> CLI</td><td><span class="badge-ok">SAĞLANDI</span></td></tr>
      </tbody>
    </table>

    <div class="doc-footer">
      <span>Bölüm 1 — Güncellenmiş 1. Teslim: Gereksinimler ve NFR Doğrulaması</span>
      <span>Sayfa 2 / 16</span>
    </div>
  </div>

  <!-- ================= SAYFA 3: BÖLÜM 1 DEVAM (TECH STACK & WP1-WP6) ================= -->
  <div class="page">
    <div class="section-banner">BÖLÜM 1 (DEVAM) — GERÇEKLENEN TEKNOLOJİ YIĞINI VE İŞ PAKETLERİ</div>

    <h2>1.4 Gerçeklenen Teknoloji Yığını (Updated Tech Stack)</h2>
    <table class="compact-table">
      <thead><tr><th style="width:24%;">Katman</th><th style="width:36%;">Kullanılan Teknolojiler &amp; Araçlar</th><th style="width:40%;">Mimari Görev ve Gerekçe</th></tr></thead>
      <tbody>
        <tr><td><strong>Düşük Seviyeli Sensör</strong></td><td>C (GCC <code>-Wall -Wextra -O2</code>), POSIX <code>forkpty</code>, <code>termios</code>, <code>clock_gettime</code>, <code>prctl</code>, <code>AF_UNIX</code></td><td>Milisaniye altı zaman damgası, sıfır yazım gecikmesi, şeffaf <code>/bin/bash</code>, parola maskeleme ve anında <code>PDEATHSIG</code> kapatma.</td></tr>
        <tr><td><strong>Yapay Zeka (Eğitim)</strong></td><td>Python 3.12, PyTorch 2.x (2-Katmanlı LSTM), Stable-Baselines3 (PPO), Gymnasium, Scikit-learn</td><td>CMU (51 kişi, 20.400 örnek) + kişisel/çok kullanıcılı profil eğitimi, 5 eylemli RL savunma politikası, ROC/AUC ve EER analizi.</td></tr>
        <tr><td><strong>Uç Nokta Çıkarımı</strong></td><td>Zero-PyTorch Edge Runtime (Saf NumPy BLAS + <code>231.5 KB</code> <code>.npz</code>)</td><td>1 GB PyTorch bellek yükünü kaldırarak <code>19.7–24.9 MB</code> RAM ve <code>4.11 ms</code> çıkarım süresi ile <code>2.24e-8</code> bit-eşitliği sağlama.</td></tr>
        <tr><td><strong>Müdahale &amp; Ağ</strong></td><td>Linux <code>iptables</code> (<code>INSIDER_DEFENSE</code> zinciri), <code>os.kill(SIGKILL)</code>, <code>threading.Timer</code> (TTL)</td><td>Cerrahi oturum sonlandırma, yönetici <code>whitelist_ips</code> koruması, tekrarlı ihlalde IP karantinası ve otomatik TTL açma.</td></tr>
        <tr><td><strong>SIEM &amp; Çekirdek Log</strong></td><td>Wazuh Manager <code>4.14.11</code>, <code>wazuh-logtest</code>, Linux <code>auditd</code> (7 özel kural)</td><td>Özel <code>100200–100203</code> XML kuralları, MITRE ATT&amp;CK <code>T1078</code>/<code>T1021.004</code> korelasyonu ve hassas dosya erişim denetimi.</td></tr>
        <tr><td><strong>Dağıtım &amp; Kalite</strong></td><td><code>systemd</code> (<code>cgroups v2</code>), <code>install.sh</code>, <code>insider-defense</code> CLI, <code>pytest</code> (8/8), Git/SSH-443</td><td>7/24 servis yönetimi, tek satırlık bulut VPS kurulumu ve otomatik birim/entegrasyon regresyon testi.</td></tr>
      </tbody>
    </table>

    <h2>1.5 Güncellenmiş Proje İş Paketleri ve İlerleme Durumu (200 Adam-Saat)</h2>
    <table class="compact-table">
      <thead>
        <tr><th style="width:36%;">İş Paketi (Modül / Bileşen)</th><th style="width:11%;">Süre</th><th style="width:9%;">Yük</th><th style="width:13%;">Durum</th><th style="width:31%;">Tamamlanan Somut Çıktılar</th></tr>
      </thead>
      <tbody>
        <tr><td><strong>WP1:</strong> Literatür Taraması, Mimari Tasarım ve Proje Planlaması</td><td>20 Saat</td><td>%10</td><td><span class="badge-ok">%100 Bitti</span></td><td>19 doğrulanmış kaynak, 11 tam metin PDF, 9 çalışmalı karşılaştırmalı literatür analizi, mimari dokümanlar.</td></tr>
        <tr><td><strong>WP2:</strong> Test Ortamının Kurulumu ve Wazuh/Log Altyapısının Hazırlanması</td><td>30 Saat</td><td>%15</td><td><span class="badge-ok">%100 Bitti</span></td><td>Ubuntu 24.04 ortamı, 7 <code>auditd</code> kuralı, canlı Wazuh 4.14.11, Rules <code>100200–100203</code> canlı alarm doğrulaması.</td></tr>
        <tr><td><strong>WP3:</strong> Davranışsal Veri Toplama, Özellik Çıkarımı (Feature Extraction)</td><td>40 Saat</td><td>%20</td><td><span class="badge-ok">%100 Bitti</span></td><td>Şeffaf <code>forkpty()</code> C sensörü, CMU veri yükleyici, çok kullanıcılı <code>enroll_user.py</code>, düşünme molası tavanı.</td></tr>
        <tr><td><strong>WP4:</strong> PyTorch ile LSTM ve RL Modellerinin Geliştirilmesi ve Eğitimi</td><td>50 Saat</td><td>%25</td><td><span class="badge-ok">%100 Bitti</span></td><td>LSTM (<code>ROC-AUC 0.9898</code>; CMU <code>0.9839</code>), PPO (<code>+162.1</code> ödül), Zero-PyTorch Edge NumPy aktarıcısı.</td></tr>
        <tr><td><strong>WP5:</strong> C/Python ile Otonom Müdahale Modülünün Sisteme Entegrasyonu</td><td>30 Saat</td><td>%15</td><td><span class="badge-ok">%100 Bitti</span></td><td>Çoklu oturum izolasyonu, <code>iptables</code> Whitelist/TTL, <code>systemd</code> (<code>19.7 MB</code>, <code>%5 CPU</code>), <code>install.sh</code> &amp; CLI, <code>8/8 pytest</code>.</td></tr>
        <tr><td><strong>WP6:</strong> Performans Testleri, 3. Ödev (SDD) ve Bitirme Tezi Raporlama</td><td>30 Saat</td><td>%15</td><td><span class="badge">%75 Sürüyor</span></td><td>7 adet 300 DPI tez grafiği ve 3. Ödev (SDD + 6 UML) tamamlandı; bulut VPS çoklu arkadaş testi ve nihai tez kaldı.</td></tr>
        <tr><td><strong>TOPLAM</strong></td><td><strong>200 Saat</strong></td><td><strong>%100</strong></td><td><strong>~%96</strong></td><td><strong>Tüm teknik çekirdek, testler ve SDD hazır.</strong></td></tr>
      </tbody>
    </table>

    <h2>1.6 Temel Güvenlik Garantileri (Doğrulanmış Tasarım Kısıtları)</h2>
    <ul style="font-size:8.4pt; line-height:1.35;">
      <li><strong>Yanlış Pozitif Koruması:</strong> <code>streak &lt; 3</code> iken PPO tahmini ne olursa olsun <code>action_id &lt;= 2</code> ile sınırlandırılır; tek bir uzun okuma/düşünme molası (ör. 10.5 sn) oturumu kesinlikle kapatmaz.</li>
      <li><strong>Cerrahi Çoklu Oturum İzolasyonu:</strong> Aynı IP ve aynı kullanıcı adından açılan iki SSH oturumunda, yalnızca tehdit üreten PID (<code>sess_user_PID</code>) <code>SIGKILL</code> ile sonlandırılır; kardeş oturum kesintisiz çalışmaya devam eder.</li>
      <li><strong>Kendini Kilitlememe (Anti-Lockout):</strong> <code>127.0.0.1</code>, <code>::1</code> ve <code>config.yaml</code> içindeki <code>whitelist_ips</code> yönetici adresleri hiçbir koşulda <code>iptables DROP</code> kuralına alınmaz; bloklanan dış IP'ler TTL süresi dolunca otomatik açılır.</li>
    </ul>

    <div class="doc-footer">
      <span>Bölüm 1 — Güncellenmiş 1. Teslim: Teknoloji Yığını ve İş Paketleri</span>
      <span>Sayfa 3 / 16</span>
    </div>
  </div>

  <!-- ================= SAYFA 4-9: BÖLÜM 2 (GÜNCELLENMİŞ 2. ÖDEV — 6 SOC EKRANI) ================= -->
  <div class="page">
    <div class="section-banner">BÖLÜM 2 — GÜNCELLENMİŞ SİSTEM ARAYÜZ TASARIMLARI (2. ÖDEV REVİZYONU)</div>
    <h2>Ekran 1: Güvenli Analist Giriş ve Kimlik Doğrulama Ekranı</h2>
    <p>
      SOC analistlerinin ve güvenlik mühendislerinin <strong>SENTINEL-AI Komuta Konsolu</strong>'na güvenli erişim sağladığı giriş ekranıdır.
      Zero Trust ilkesi gereği yönetim arayüzünün yetkisiz erişime karşı korunması amacıyla rol tabanlı erişim (RBAC) ve FIDO2 donanım anahtarı doğrulaması birlikte kurgulanmıştır.
    </p>
    <div class="screen-container">
      <img class="screen-img" src="ui_screens/screen1.png" alt="Ekran 1: Analist Girişi">
      <div class="screen-caption">Şekil 2.1: Güvenli Analist Kimlik Doğrulama Ekranı (RBAC Rol Seçimi ve FIDO2/YubiKey MFA Entegrasyonu)</div>
    </div>
    <h3>Güncellenmiş İşlevsel Bileşenler:</h3>
    <ul>
      <li><span class="badge">Rol Tabanlı Erişim (RBAC):</span> <strong>SOC Analisti</strong> (salt-okunur oturum, risk ve Wazuh alarm izleme) ile <strong>Güvenlik Mühendisi</strong> (politika eşiği değiştirme, <code>whitelist_ips</code> yönetimi, <code>insider-defense unblock</code> yetkisi) ayrılır.</li>
      <li><span class="badge">FIDO2 / Step-Up MFA:</span> Parola sızıntısına karşı WebAuthn/YubiKey doğrulaması zorunludur; ayrıca üst yetkili yöneticilerin şüpheli pano yapıştırma (paste) anlarında Step-Up doğrulama alması öngörülmüştür.</li>
      <li><span class="badge">Uçtan Uca TLS &amp; Audit:</span> Tüm oturum açma denemeleri 256-bit TLS üzerinden yürütülür ve <code>auditd</code> denetim iziyle ilişkilendirilir.</li>
    </ul>
    <div class="doc-footer">
      <span>Bölüm 2 — Güncellenmiş 2. Teslim: Sistem Arayüz Tasarımları (Ekran 1 / 6)</span>
      <span>Sayfa 4 / 16</span>
    </div>
  </div>

  <div class="page">
    <div class="section-banner">BÖLÜM 2 — SİSTEM ARAYÜZ TASARIMLARI (DEVAM)</div>
    <h2>Ekran 2: SOC Komuta Merkezi &amp; Genel Tehdit İzleme Paneli</h2>
    <p>
      Sunucu altyapısındaki tüm çok kullanıcılı aktif SSH oturumlarının sağlık durumunu, anlık LSTM risk puanlarını, SLA gecikmesini ve otonom müdahale istatistiklerini tek ekranda birleştiren üst yönetim panelidir (Executive Dashboard).
    </p>
    <div class="screen-container">
      <img class="screen-img" src="ui_screens/screen2.png" alt="Ekran 2: SOC Dashboard">
      <div class="screen-caption">Şekil 2.2: Merkezi Güvenlik Paneli (KPI Kartları, Çok Kullanıcılı SSH Tablosu ve Anomali Dağılım Grafiği)</div>
    </div>
    <h3>Güncellenmiş İşlevsel Bileşenler:</h3>
    <ul>
      <li><span class="badge">Üst KPI &amp; Sağlık Kartları:</span> Aktif SSH oturumları, otonom <code>SIGKILL</code> sayısı, <code>INSIDER_DEFENSE</code> zincirindeki karantina IP sayısı ve <code>insider-defense status</code> üzerinden okunan canlı daemon sağlığı (<code>19.7–24.9 MB</code> RAM, <code>CPUQuota=5%</code>) izlenir.</li>
      <li><span class="badge">SLA Gecikme Göstergesi:</span> <code>&lt; 500 ms</code> fonksiyonel olmayan gereksinimi canlı olarak denetlenir (Edge NumPy ortalama <strong>4.11 ms</strong> çıkarım, 355 canlı SSH olayında medyan <strong>47.05 ms</strong> ile %100 SLA uyumu doğrulanmıştır).</li>
      <li><span class="badge">Çok Kullanıcılı Oturum Tablosu:</span> Her oturumun kullanıcı adı, aktif profili (<code>profile:&lt;user&gt;</code> / <code>default</code>), kaynak IP'si, risk skoru ve PPO kararı listelenir; eş zamanlı oturumlarda yalnızca riskli PID kırmızı ile vurgulanır.</li>
    </ul>
    <div class="doc-footer">
      <span>Bölüm 2 — Güncellenmiş 2. Teslim: Sistem Arayüz Tasarımları (Ekran 2 / 6)</span>
      <span>Sayfa 5 / 16</span>
    </div>
  </div>

  <div class="page">
    <div class="section-banner">BÖLÜM 2 — SİSTEM ARAYÜZ TASARIMLARI (DEVAM)</div>
    <h2>Ekran 3: Canlı SSH Oturumu ve Biyometrik Tuş Dinamiği İzleme Ekranı</h2>
    <p>
      Şüpheli bir SSH oturumu seçildiğinde analistin milisaniyelik tuş dinamiği telemetrisini ve Edge LSTM modelinin anlık karar gerekçesini derinlemesine incelemesini sağlayan adli analiz ekranıdır.
    </p>
    <div class="screen-container">
      <img class="screen-img" src="ui_screens/screen3.png" alt="Ekran 3: Tuş Dinamiği İzleme">
      <div class="screen-caption">Şekil 2.3: Canlı Biyometrik Tuş Dinamiği, Uçuş Süresi Dalga Grafiği ve LSTM Risk İnceleme Ekranı</div>
    </div>
    <h3>Güncellenmiş İşlevsel Bileşenler:</h3>
    <ul>
      <li><span class="badge">Edge LSTM Risk &amp; EMA Göstergesi:</span> 2-katmanlı 64-birimli LSTM modelinin (kişisel profilde <strong>ROC-AUC 0.9898</strong>, 51 insanlı CMU'da <strong>0.9839</strong>) ürettiği anlık risk ve yumuşatılmış EMA risk eğrisi birlikte sunulur.</li>
      <li><span class="badge">Flight Time Dalga Grafiği &amp; Mola Filtresi:</span> Yetkili kullanıcının normal ritim bandı ile saldırganın anomali sıçramaları karşılaştırılır; <code>&gt; 2000 ms</code> düşünme molalarının <code>1200 ms</code> tavanına çekilerek yanlış alarm üretmediği görülür.</li>
      <li><span class="badge">Gizlilik Korumalı Telemetri:</span> Yeni şeffaf <code>forkpty()</code> C sensörü sayesinde <code>sudo</code>/parola istemlerinde <code>ECHO=0</code> algılanıp <code>key_code=0</code> maskelenir; analist ekranına hiçbir parola karakteri yansımaz.</li>
    </ul>
    <div class="doc-footer">
      <span>Bölüm 2 — Güncellenmiş 2. Teslim: Sistem Arayüz Tasarımları (Ekran 3 / 6)</span>
      <span>Sayfa 6 / 16</span>
    </div>
  </div>

  <div class="page">
    <div class="section-banner">BÖLÜM 2 — SİSTEM ARAYÜZ TASARIMLARI (DEVAM)</div>
    <h2>Ekran 4: Otonom Savunma ve Güvenlik Duvarı İzolasyon Konsolu</h2>
    <p>
      PPO pekiştirmeli öğrenme ajanının verdiği 5 aşamalı savunma kararlarının, Linux çekirdek eyleyicileri (<code>os.kill(SIGKILL)</code> ve <code>iptables INSIDER_DEFENSE</code>) tarafından nasıl icra edildiğini ve karantina listesini yöneten operasyon konsoludur.
    </p>
    <div class="screen-container">
      <img class="screen-img" src="ui_screens/screen4.png" alt="Ekran 4: Savunma ve Güvenlik Duvarı">
      <div class="screen-caption">Şekil 2.4: 5 Aşamalı Otonom Savunma Merdiveni ve iptables INSIDER_DEFENSE Karantina Yönetim Konsolu</div>
    </div>
    <h3>Güncellenmiş İşlevsel Bileşenler:</h3>
    <ul>
      <li><span class="badge">5 Aşamalı Eskalasyon Merdiveni:</span> <strong>0-ALLOW</strong> → <strong>1-AUDIT_INCREASE</strong> → <strong>2-RATE_LIMIT</strong> (<code>streak &lt; 3</code> güvenlik tavanı) → <strong>3-TERMINATE_SESSION</strong> (1. ihlalde cerrahi PID <code>SIGKILL</code>) → <strong>4-ISOLATE_IP</strong> (tekrarlı ihlalde <code>iptables DROP</code>).</li>
      <li><span class="badge">Whitelist &amp; Otomatik TTL Karantina:</span> Karantina tablosunda bloklu IP'ler ve kalan TTL süreleri (varsayılan <code>15 dk</code>) gösterilir; <code>whitelist_ips</code> altındaki yönetici IP'leri kilitlenmeye karşı korunur ve tek tıkla (<code>insider-defense unblock</code>) engel kaldırılabilir.</li>
      <li><span class="badge">Kardeş Oturum Koruması:</span> Öldürülen oturumun (<code>terminated_sessions</code>) sokette bekleyen artık paketleri yok sayılır; aynı kullanıcının diğer masum SSH oturumu asla kesilmez.</li>
    </ul>
    <div class="doc-footer">
      <span>Bölüm 2 — Güncellenmiş 2. Teslim: Sistem Arayüz Tasarımları (Ekran 4 / 6)</span>
      <span>Sayfa 7 / 16</span>
    </div>
  </div>

  <div class="page">
    <div class="section-banner">BÖLÜM 2 — SİSTEM ARAYÜZ TASARIMLARI (DEVAM)</div>
    <h2>Ekran 5: Wazuh SIEM Olay ve Alarm İnceleme Ekranı</h2>
    <p>
      Otonom savunma motorunun <code>/var/log/insider_defense/alerts.json</code> dosyasına yazdığı yapılandırılmış JSON olaylarının, canlı <strong>Wazuh Manager 4.14.11</strong> motoru tarafından çözümlenip MITRE ATT&amp;CK taksonomisiyle zenginleştirildiği SIEM ekranıdır.
    </p>
    <div class="screen-container">
      <img class="screen-img" src="ui_screens/screen5.png" alt="Ekran 5: Wazuh SIEM">
      <div class="screen-caption">Şekil 2.5: Wazuh 4.14.11 Özel Kural Kümesi (100200–100203) ve MITRE ATT&amp;CK JSON Alarm İnceleme Ekranı</div>
    </div>
    <h3>Güncellenmiş ve Canlı Doğrulanmış Kural Eşleşmeleri:</h3>
    <ul>
      <li><span class="badge">Wazuh Özel Kural Kümesi (Canlı Doğrulandı):</span>
        <strong>100200 (Level 3):</strong> Rutin sistem telemetrisi (<code>ALLOW</code>) •
        <strong>100201 (Level 8):</strong> Biyometrik anomali (<code>AUDIT_INCREASE</code>/<code>RATE_LIMIT</code>, <strong>MITRE T1078</strong>) •
        <strong>100202 (Level 12):</strong> Otonom SSH oturum sonlandırma (<code>TERMINATE_SESSION</code>, <strong>MITRE T1078.003</strong>) •
        <strong>100203 (Level 14 — Kritik):</strong> Host/IP izolasyonu (<code>ISOLATE_IP</code>, <strong>MITRE T1078 + T1021.004</strong>).
      </li>
      <li><span class="badge">Suricata Çakışma Düzeltmesi:</span> Wazuh'un yerleşik Suricata kuralı (<code>86600</code>) ile çakışmayı önlemek için JSON olay alanı <code>defense_event</code> olarak güncellenmiş ve kullanıcı eşleştirmesi <code>$(dstuser)</code> ile doğrulanmıştır.</li>
      <li><span class="badge">Çekirdek <code>auditd</code> Korelasyonu:</span> <code>/etc/passwd</code>, <code>/etc/shadow</code>, <code>/etc/sudoers</code> ve <code>sshd_config</code> erişimleri <code>key="insider_defense"</code> etiketiyle eşzamanlı kaydedilir.</li>
    </ul>
    <div class="doc-footer">
      <span>Bölüm 2 — Güncellenmiş 2. Teslim: Sistem Arayüz Tasarımları (Ekran 5 / 6)</span>
      <span>Sayfa 8 / 16</span>
    </div>
  </div>

  <div class="page">
    <div class="section-banner">BÖLÜM 2 — SİSTEM ARAYÜZ TASARIMLARI (DEVAM)</div>
    <h2>Ekran 6: Yapay Zeka Savunma Politikası ve Eşik Yapılandırma Ekranı</h2>
    <p>
      Güvenlik mühendislerinin anomali eşiklerini, insan düşünme molası toleransını, çok kullanıcılı profil yönetimini ve <code>systemd</code> kaynak kotalarını <code>config/config.yaml</code> üzerinden yönettiği yapılandırma ekranıdır.
    </p>
    <div class="screen-container">
      <img class="screen-img" src="ui_screens/screen6.png" alt="Ekran 6: Politika ve Ayarlar">
      <div class="screen-caption">Şekil 2.6: Yapay Zeka Savunma Politikası, Düşünme Molası Toleransı ve systemd Kaynak Denetim Ekranı</div>
    </div>
    <h3>Güncellenmiş İşlevsel Bileşenler:</h3>
    <ul>
      <li><span class="badge">Düşünme Molası &amp; Pencere Ayarları:</span> Tavan eşiği (<code>2000 ms → 1200 ms</code>), minimum tetikleme tuşu (<code>min_keys=8</code>) ve kayar pencere uzunluğu (<code>window_size=30</code>) yapılandırılır.</li>
      <li><span class="badge">PPO Eskalasyon Politikası:</span> Oturum kesme için gereken minimum ardışık anomali sayısı (<code>streak &gt;= 3</code>) ve tekrarlı IP karantina süresi (<code>block_duration_minutes: 15</code>) yönetilir.</li>
      <li><span class="badge">Zero-PyTorch Edge &amp; Çok Kullanıcılı Hot-Reload:</span> <code>CPUQuota=5%</code> ve <code>MemoryMax=512M</code> sınırları denetlenir; <code>insider-defense enroll --user &lt;isim&gt;</code> ile oluşturulan yeni <code>.npz</code> profilleri servis kesilmeden otomatik devreye girer.</li>
    </ul>
    <div class="doc-footer">
      <span>Bölüm 2 — Güncellenmiş 2. Teslim: Sistem Arayüz Tasarımları (Ekran 6 / 6)</span>
      <span>Sayfa 9 / 16</span>
    </div>
  </div>

  <!-- ================= SAYFA 10: BÖLÜM 3 — UML 1 (USE CASE) ================= -->
  <div class="page">
    <div class="section-banner">BÖLÜM 3 — YAZILIM TASARIMI UML 2.5 DİYAGRAMLARI (SİSTEM MİMARİSİ)</div>
    <h2>3.1 Kullanım Senaryosu (Use Case) Diyagramı</h2>
    <p>
      Sistemin dış aktörlerle (<em>Yetkili Sistem Yöneticisi</em>, <em>İç Tehdit / Saldırgan</em>, <em>SOC Analisti / Güvenlik Mühendisi</em> ve harici <em>Wazuh SIEM &amp; Linux auditd</em>) olan fonksiyonel etkileşim sınırlarını tanımlar. Her SSH oturumu <code>&lt;&lt;include&gt;&gt;</code> ilişkisiyle gerçek zamanlı LSTM analizine bağlanır; yalnızca ardışık anomali koşulu (<code>streak &gt;= 3</code>) sağlandığında <code>&lt;&lt;extend&gt;&gt;</code> ile otonom müdahale tetiklenir.
    </p>

    <div class="uml-box">
      {SVG_USE_CASE}
      <div class="screen-caption">Şekil 3.1: Autonomous Insider Threat Biometric Defense — UML 2.5 Kullanım Senaryosu (Use Case) Diyagramı</div>
    </div>

    <table>
      <thead><tr><th style="width:12%;">Kod</th><th style="width:24%;">Aktör(ler)</th><th style="width:64%;">Senaryo Özeti ve Tetikleme Koşulu</th></tr></thead>
      <tbody>
        <tr><td><strong>UC1–UC2</strong></td><td>Yetkili Sistem Yöneticisi</td><td>Şeffaf <code>forkpty</code> SSH oturumu açar; <code>insider-defense enroll</code> ile 1 dakikalık kişisel <code>.npz</code> profilini kaydeder.</td></tr>
        <tr><td><strong>UC3–UC4</strong></td><td>Sistem / PPO Motoru</td><td>Her tuşta Edge LSTM riski hesaplanır; <code>risk &gt;= 0.80 &amp;&amp; streak &gt;= 3</code> sağlandığında <code>SIGKILL</code> / <code>iptables DROP</code> uygulanır.</td></tr>
        <tr><td><strong>UC5</strong></td><td>İç Tehdit / Saldırgan</td><td>Çalınmış parola/anahtarla SSH'a sızar; farklı yazım ritmi veya bot/paste enjeksiyonu nedeniyle milisaniyede tespit edilip izole edilir.</td></tr>
        <tr><td><strong>UC6–UC8</strong></td><td>SOC Analisti &amp; Wazuh</td><td>Wazuh <code>100200–100203</code> alarmlarını inceler; CLI üzerinden <code>status</code>, <code>whitelist</code>, <code>unblock</code> ve çok kullanıcılı profil yönetimini yürütür.</td></tr>
      </tbody>
    </table>

    <div class="doc-footer">
      <span>Bölüm 3 — UML 2.5 Yazılım Tasarımı: Use Case Diyagramı (1 / 6)</span>
      <span>Sayfa 10 / 16</span>
    </div>
  </div>

  <!-- ================= SAYFA 11: BÖLÜM 3 — UML 2 (COMPONENT) ================= -->
  <div class="page">
    <div class="section-banner">BÖLÜM 3 — UML 2.5 DİYAGRAMLARI (DEVAM)</div>
    <h2>3.2 Bileşen (Component) Diyagramı — System-of-Systems Mimarisi</h2>
    <p>
      Yazılımın fiziksel modül sınırlarını ve katmanlar arası veri arayüzlerini gösterir. <em>Palmer vd. (2024)</em> tarafından önerilen <strong>System-of-Systems</strong> tasarım desenine uygun olarak; düşük seviyeli C sensörü (Katman 1), hafif Edge LSTM + PPO yapay zeka çekirdeği (Katman 2), çekirdek eyleyicileri ve Wazuh SIEM (Katman 3) ile yönetim CLI'si (Katman 4) gevşek bağlı (loosely coupled) bileşenler halinde ayrılmıştır.
    </p>

    <div class="uml-box">
      {SVG_COMPONENT}
      <div class="screen-caption">Şekil 3.2: System-of-Systems Yaklaşımlı UML 2.5 Bileşen (Component) Diyagramı</div>
    </div>

    <h3>Bileşenler Arası Arayüz ve Tasarım Kararları:</h3>
    <ul>
      <li><strong>Bloklamayan IPC (<code>AF_UNIX SOCK_DGRAM</code>):</strong> C sensörü <code>MSG_DONTWAIT</code> bayrağıyla çalışır; savunma daemon'ı yeniden başlarken dahi kullanıcının SSH terminali asla donmaz.</li>
      <li><strong>Eğitim ve Çıkarım Ayrımı:</strong> Ağır PyTorch/SB3 bağımlılıkları yalnızca <code>enroll_user.py</code> ve eğitim betiklerinde kullanılır; 7/24 çalışan daemon yalnızca <code>EdgeLSTMDetector</code> + <code>EdgePPOPolicy</code> (NumPy) yükleyerek <code>19.7 MB</code> RAM'de kalır.</li>
      <li><strong>Modüler Değiştirilebilirlik:</strong> Güvenlik duvarı arka ucu (<code>iptables</code> / <code>ufw</code>) ve SIEM çıkışı (<code>alerts.json</code> / Wazuh soketi) arayüz arkasında soyutlanmıştır.</li>
    </ul>

    <div class="doc-footer">
      <span>Bölüm 3 — UML 2.5 Yazılım Tasarımı: Component Diyagramı (2 / 6)</span>
      <span>Sayfa 11 / 16</span>
    </div>
  </div>

  <!-- ================= SAYFA 12: BÖLÜM 3 — UML 3 (CLASS) ================= -->
  <div class="page">
    <div class="section-banner">BÖLÜM 3 — UML 2.5 DİYAGRAMLARI (DEVAM)</div>
    <h2>3.3 Sınıf (Class) Diyagramı — Gerçek Kod Tabanı Nesne Modeli</h2>
    <p>
      Projenin <code>src/</code> dizininde gerçeklenmiş Python sınıflarını, temel niteliklerini, yöntemlerini ve bileşim (<em>composition</em>) ilişkilerini birebir yansıtır. <code>DefenseOrchestrator</code> sınıfı merkezi arabulucu (<em>Mediator / Facade</em>) görevini üstlenerek özellik çıkarımı, çok kullanıcılı Edge model önbelleği, RL karar motoru ve çekirdek eyleyicileri koordine eder.
    </p>

    <div class="uml-box">
      {SVG_CLASS}
      <div class="screen-caption">Şekil 3.3: Gerçek src/ Kod Tabanına Birebir Uyumlu UML 2.5 Sınıf (Class) Diyagramı</div>
    </div>

    <ul>
      <li><strong><code>DefenseOrchestrator</code> ↔ <code>EdgeLSTMDetector</code> (<code>1..*</code>):</strong> Her kayıtlı Linux kullanıcısının <code>.npz</code> dosyası dosya değişiklik zamanına (<code>mtime</code>) göre önbelleklenir ve güncellemede otomatik sıcak yüklenir.</li>
      <li><strong><code>FeatureExtractor</code> ◆→ <code>SessionBuffer</code> (<code>0..*</code>):</strong> Her aktif SSH oturumu izole bir <code>deque(maxlen=30)</code> tamponunda tutulduğundan eşzamanlı çoklu oturumlar birbirinin tuş verisini kirletmez.</li>
      <li><strong><code>DefenseAgent</code> ◆→ <code>EdgePPOPolicy</code>:</strong> <code>DefenseEnv</code> (Gymnasium) ortamında eğitilen SB3 PPO ağırlıklarını deterministik çalıştırır ve üzerinde <code>streak &gt;= 3</code> güvenlik kalkanı uygular.</li>
    </ul>

    <div class="doc-footer">
      <span>Bölüm 3 — UML 2.5 Yazılım Tasarımı: Class Diyagramı (3 / 6)</span>
      <span>Sayfa 12 / 16</span>
    </div>
  </div>

  <!-- ================= SAYFA 13: BÖLÜM 3 — UML 4 (SEQUENCE) ================= -->
  <div class="page">
    <div class="section-banner">BÖLÜM 3 — UML 2.5 DİYAGRAMLARI (DEVAM)</div>
    <h2>3.4 Sıralama (Sequence) Diyagramı — Gerçek Zamanlı Müdahale Akışı</h2>
    <p>
      Tek bir SSH tuş vuruşunun yakalanmasından başlayıp Edge LSTM çıkarımı, PPO politika kararı, otonom oturum/IP müdahalesi ve Wazuh SIEM alarm üretimine kadar geçen uçtan uca zamansal etkileşimi gösterir. <code>alt</code> bloğu, meşru kullanıcı (düşünme molası dahil), şüpheli sapma ve doğrulanmış iç tehdit dallanmalarını açıkça ayırır.
    </p>

    <div class="uml-box">
      {SVG_SEQUENCE}
      <div class="screen-caption">Şekil 3.4: &lt; 500 ms SLA Uçtan Uca Otonom Müdahale Akışı — UML 2.5 Sıralama (Sequence) Diyagramı</div>
    </div>

    <ul>
      <li><strong>Ölçülen Zaman Bütçesi:</strong> C sensör IPC (<code>&lt;1 ms</code>) + Edge LSTM (<code>~3.9 ms</code>) + Edge PPO (<code>&lt;0.2 ms</code>) + <code>os.kill(SIGKILL)</code> + Wazuh JSON yazımı toplamda canlı ortamda <strong>4.94 ms – 47.05 ms</strong> medyanında tamamlanmaktadır.</li>
      <li><strong>Anında Süreç Temizliği:</strong> <code>os.kill(PID, SIGKILL)</code> sensörü sonlandırdığında Linux çekirdeği <code>PR_SET_PDEATHSIG</code> üzerinden içerdeki <code>/bin/bash</code> sürecini de derhal kapatarak saldırganın tek bir ek komut daha çalıştırmasını engeller.</li>
    </ul>

    <div class="doc-footer">
      <span>Bölüm 3 — UML 2.5 Yazılım Tasarımı: Sequence Diyagramı (4 / 6)</span>
      <span>Sayfa 13 / 16</span>
    </div>
  </div>

  <!-- ================= SAYFA 14: BÖLÜM 3 — UML 5 (STATE MACHINE) ================= -->
  <div class="page">
    <div class="section-banner">BÖLÜM 3 — UML 2.5 DİYAGRAMLARI (DEVAM)</div>
    <h2>3.5 Durum Makinesi (State Machine) Diyagramı — 5 Aşamalı Eskalasyon</h2>
    <p>
      Aktif bir SSH oturumunun yaşam döngüsü boyunca <code>DefenseAgent</code> ve <code>DefenseOrchestrator</code> denetiminde geçtiği durumları ve kesin koruma koşullarını (<em>guard conditions</em>) tanımlar. Bu durum makinesi, meşru kullanıcıların geçici duraksamalar nedeniyle mağdur edilmesini engellerken gerçek saldırganlara karşı kademeli ve kesin izolasyon sağlar.
    </p>

    <div class="uml-box">
      {SVG_STATE}
      <div class="screen-caption">Şekil 3.5: SSH Oturumu ve 5 Aşamalı Otonom Savunma Motoru — UML 2.5 Durum Makinesi Diyagramı</div>
    </div>

    <table>
      <thead><tr><th style="width:22%;">Durum (Action ID)</th><th style="width:32%;">Geçiş Koşulu (Guard)</th><th style="width:46%;">İcra Edilen Aksiyon ve Güvenlik Etkisi</th></tr></thead>
      <tbody>
        <tr><td><code>0: ALLOW</code></td><td><code>risk &lt; 0.60 &amp;&amp; ema &lt; 0.55</code></td><td>Müdahale edilmez; <code>streak = 0</code> sıfırlanır; Wazuh Rule <code>100200</code> (Lv. 3) yazılır.</td></tr>
        <tr><td><code>1: AUDIT_INCREASE</code></td><td><code>risk &gt;= 0.60</code> veya <code>ema &gt;= 0.55</code></td><td>Oturum kesilmez; Wazuh Rule <code>100201</code> (Lv. 8, MITRE <code>T1078</code>) alarmı üretilir.</td></tr>
        <tr><td><code>2: RATE_LIMIT</code></td><td><code>risk &gt;= 0.75 &amp;&amp; streak &lt; 3</code></td><td>Yıkıcı aksiyonlar kilitli kalır (<code>action &lt;= 2</code>); ritim düzelirse <code>ALLOW</code>'a geri dönülür.</td></tr>
        <tr><td><code>3: TERMINATE_SESSION</code></td><td><code>risk &gt;= 0.80 &amp;&amp; streak &gt;= 3</code></td><td>Yalnızca şüpheli PID'ye <code>SIGKILL</code>; <code>terminated_sessions</code> kaydı; Wazuh Rule <code>100202</code> (Lv. 12).</td></tr>
        <tr><td><code>4: ISOLATE_IP</code></td><td><code>offenses &gt;= 2</code> veya <code>streak &gt;= 4</code></td><td><code>iptables INSIDER_DEFENSE DROP</code> (TTL=15 dk) + Wazuh Rule <code>100203</code> (Lv. 14); <code>whitelist_ips</code> hariç.</td></tr>
      </tbody>
    </table>

    <div class="doc-footer">
      <span>Bölüm 3 — UML 2.5 Yazılım Tasarımı: State Machine Diyagramı (5 / 6)</span>
      <span>Sayfa 14 / 16</span>
    </div>
  </div>

  <!-- ================= SAYFA 15: BÖLÜM 3 — UML 6 (DEPLOYMENT) ================= -->
  <div class="page">
    <div class="section-banner">BÖLÜM 3 — UML 2.5 DİYAGRAMLARI (DEVAM)</div>
    <h2>3.6 Dağıtım (Deployment) Diyagramı — Üretim ve Bulut VPS Topolojisi</h2>
    <p>
      Sistemin fiziksel ve mantıksal donanım düğümlerine (<em>Uzak SSH İstemcileri</em>, <em>Hibrit GPU Eğitim Ortamı</em> ve <em>Hedef Linux Sunucusu / Bulut VPS</em>) nasıl konuşlandırıldığını ve ağ/IPC protokollerini gösterir. Model eğitimi ile hafif uç nokta çıkarımının ayrılması, sistemin en düşük kaynaklı bulut VPS sunucularında dahi yüksek performansla çalışmasını sağlar.
    </p>

    <div class="uml-box">
      {SVG_DEPLOYMENT}
      <div class="screen-caption">Şekil 3.6: Üretim ve Çok Kullanıcılı Bulut VPS Altyapısı — UML 2.5 Dağıtım (Deployment) Diyagramı</div>
    </div>

    <h3>Dağıtım ve Operasyon Özellikleri:</h3>
    <ul>
      <li><strong>Tek Satırlık Evrensel Kurulum:</strong> Temiz Ubuntu 22.04/24.04 veya Debian sunucuda <code>install.sh</code> çalıştırıldığında C sensörü <code>/usr/local/libexec/insider-defense/</code> altına derlenir; böylece tüm Linux kullanıcıları (<code>tester1</code>, <code>tester2</code>, <code>ardaozcan</code>) otomatik olarak şeffaf koruma altına alınır.</li>
      <li><strong>Hafif SIEM Konuşlandırması:</strong> Ağır OpenSearch/Java yığını yerine yerel <code>wazuh-manager</code> 4.14.11 paketi (14 GB'lık CVE veritabanı kapalı) kurularak düşük RAM'li sunucularda tam MITRE ATT&amp;CK kural motoru elde edilmiştir.</li>
    </ul>

    <div class="doc-footer">
      <span>Bölüm 3 — UML 2.5 Yazılım Tasarımı: Deployment Diyagramı (6 / 6)</span>
      <span>Sayfa 15 / 16</span>
    </div>
  </div>

  <!-- ================= SAYFA 16: BÖLÜM 4 — CANLI DOĞRULAMA & SONUÇ ================= -->
  <div class="page">
    <div class="section-banner">BÖLÜM 4 — CANLI DOĞRULAMA, BENCHMARK BULGULARI VE GENEL SONUÇ</div>
    <p>
      Tasarlanan yazılım mimarisi yalnızca kağıt üzerinde bırakılmamış; Ubuntu 24.04 sunucusunda 355 canlı SSH olayı, 51 gerçek insanlı CMU kıyaslaması, çoklu eşzamanlı SSH oturumu testi, canlı Wazuh 4.14.11 alarm doğrulaması ve <strong>8/8 başarılı <code>pytest</code></strong> paketi ile uçtan uca kanıtlanmıştır.
    </p>

    <div class="bench-grid">
      <div class="bench-card">
        <img src="benchmarks/fig1_roc_curve.png" alt="ROC Curve">
        <div class="bench-cap">Şekil 4.1: LSTM Biyometri ROC Eğrisi (AUC = 0.9898, EER = %6.08)</div>
      </div>
      <div class="bench-card">
        <img src="benchmarks/fig7_cmu_model_comparison.png" alt="CMU Model Comparison">
        <div class="bench-cap">Şekil 4.2: 51 Gerçek İnsanlı CMU Kıyaslaması (LSTM AUC = 0.9839)</div>
      </div>
      <div class="bench-card">
        <img src="benchmarks/fig5_edge_optimization.png" alt="Edge Optimization">
        <div class="bench-cap">Şekil 4.3: Zero-PyTorch Edge Optimizasyonu (1020 MB → 24.9 MB, 30x Hızlı)</div>
      </div>
      <div class="bench-card">
        <img src="benchmarks/fig6_live_session_timeline.png" alt="Live SSH Timeline">
        <div class="bench-cap">Şekil 4.4: Canlı SSH Oturumunda 5 Aşamalı Otonom Eskalasyon Akışı</div>
      </div>
    </div>

    <table>
      <thead><tr><th style="width:32%;">Doğrulama Senaryosu</th><th style="width:46%;">Gerçek Ölçüm ve Kanıt</th><th style="width:22%;">Sonuç</th></tr></thead>
      <tbody>
        <tr><td><strong>Canlı Düşünme Molası vs. Saldırı</strong></td><td>10.55 sn mola sonrası <code>Risk=0.042 (ALLOW)</code>; elle ritim dışı saldırıda <code>Risk=0.999</code> ile <code>7.49 ms</code>'de <code>SIGKILL</code></td><td><span class="badge-ok">0 Yanlış Kesinti</span></td></tr>
        <tr><td><strong>Eşzamanlı 2 SSH Oturumu</strong></td><td>Pencere 2 saldırıdan kesilirken aynı IP'deki Pencere 1 <code>pwd</code> çalıştırmaya devam etti</td><td><span class="badge-ok">Cerrahi İzolasyon</span></td></tr>
        <tr><td><strong>51 İnsanlı CMU &amp; PPO Testi</strong></td><td>CMU LSTM <code>0.9839 AUC</code> (OCSVM <code>0.9117</code>'yi geçti); PPO 200 bölümde <code>+162.1</code> ödül, <code>%100</code> engelleme</td><td><span class="badge-ok">Yüksek Başarım</span></td></tr>
        <tr><td><strong>Wazuh SIEM &amp; Otomatik Test</strong></td><td>Gerçek SSH saldırısı <code>Rule 100203 (Lv.14, T1078+T1021.004)</code> üretti; <code>pytest</code> <strong>8/8 PASSED</strong></td><td><span class="badge-ok">Tam Doğrulandı</span></td></tr>
      </tbody>
    </table>

    <h2>Genel Değerlendirme ve Tez Yol Haritası</h2>
    <p>
      Bu Yazılım Tasarımı Dokümanı; güncellenmiş gereksinimler, 6 koyu tema SOC arayüzü, 6 standart UML 2.5 diyagramı ve canlı Ubuntu 24.04 doğrulama verileriyle projenin yazılım mimarisini eksiksiz biçimde ortaya koymaktadır. Sonraki aşamada aynı mimari tek satır <code>install.sh</code> ile temiz bir bulut VPS sunucusuna konuşlandırılarak çoklu gerçek kullanıcı saha deneyleri toplanacak ve elde edilen tüm tasarım diyagramları ile bulgular doğrudan yıl sonu <strong>BAİBÜ Lisans Bitirme Tezi</strong>'ne aktarılacaktır.
    </p>

    <div class="doc-footer">
      <span>Selçuk Arda Özcan — Bitirme Projesi 3. Teslim (Yazılım Tasarımı Dokümanı &amp; UML 2.5)</span>
      <span>Sayfa 16 / 16</span>
    </div>
  </div>

</body>
</html>
"""

html_path = os.path.join(DOCS_DIR, "assignment3_report.html")
with open(html_path, "w", encoding="utf-8") as f:
    f.write(HTML_DOC)

print(f"[+] 6 vector SVG UML diagrams saved to: {UML_DIR}")
print(f"[+] 16-page Assignment 3 HTML generated: {html_path}")
