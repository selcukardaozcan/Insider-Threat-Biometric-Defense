(() => {
  const state = {
    user: null,
    overview: null,
    selectedSession: "",
    sse: null,
    siemEvents: [],
    activeTab: "dashboard",
    refreshing: false,
    refreshTimer: null,
    pollInterval: null,
    lastSessionsKey: "",
  };

  const $ = (id) => document.getElementById(id);

  function showToast(msg, isError = false) {
    const el = $("toast");
    el.textContent = msg;
    el.className = "toast" + (isError ? " err" : "");
    clearTimeout(el._t);
    el._t = setTimeout(() => el.classList.add("hidden"), 3400);
  }

  async function api(url, opts = {}) {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json", ...(opts.headers || {}) },
      credentials: "same-origin",
      ...opts,
    });
    if (res.status === 401) {
      enterLogin();
      throw new Error("Oturum süresi doldu.");
    }
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(data.detail || `HTTP ${res.status}`);
    }
    return data;
  }

  function esc(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function badgeHtml(action) {
    const safe = esc(action || "ALLOW");
    return `<span class="badge badge-${safe}">${safe}</span>`;
  }

  function enterLogin() {
    if (state.sse) {
      state.sse.close();
      state.sse = null;
    }
    if (state.pollInterval) {
      clearInterval(state.pollInterval);
      state.pollInterval = null;
    }
    state.user = null;
    $("app-view").classList.add("hidden");
    $("login-view").classList.remove("hidden");
  }

  function enterApp(user) {
    state.user = user;
    $("login-view").classList.add("hidden");
    $("app-view").classList.remove("hidden");

    const isEngineer = user.role === "engineer";
    $("user-badge").textContent = `${user.display_name} (${isEngineer ? "Mühendis" : "Salt-Okunur"})`;

    document.querySelectorAll(".engineer-only").forEach((el) => {
      el.disabled = !isEngineer;
      el.title = isEngineer ? "" : "Bu işlem yalnızca Güvenlik Mühendisi (admin) yetkisiyle yapılabilir";
    });
    document.querySelectorAll(".engineer-input").forEach((el) => {
      el.disabled = !isEngineer;
    });

    refreshAll();
    connectSSE();
    if (state.pollInterval) clearInterval(state.pollInterval);
    state.pollInterval = setInterval(() => {
      if (state.user && state.activeTab === "dashboard") refreshAll();
    }, 5000);
  }

  function scheduleRefresh(delayMs = 800) {
    if (state.refreshTimer) return;
    state.refreshTimer = setTimeout(() => {
      state.refreshTimer = null;
      refreshAll();
    }, delayMs);
  }

  function connectSSE() {
    if (state.sse) state.sse.close();
    const ind = $("sse-indicator");
    try {
      const es = new EventSource("/api/stream");
      state.sse = es;
      es.addEventListener("connected", () => {
        ind.textContent = "SSE Canlı Akış: AKTİF";
        ind.style.color = "#10B981";
      });
      es.addEventListener("alert", () => {
        scheduleRefresh(800);
      });
      es.onerror = () => {
        ind.textContent = "SSE Yeniden Bağlanıyor...";
        ind.style.color = "#F59E0B";
      };
    } catch {
      ind.textContent = "Otomatik Yenileme (5 sn)";
    }
  }

  async function refreshAll() {
    if (state.refreshing) return;
    state.refreshing = true;
    try {
      const ov = await api("/api/overview");
      state.overview = ov;
      renderOverview(ov);
      if (state.activeTab === "biometrics") await loadBiometricTrace();
      if (state.activeTab === "siem") await loadSiemEvents();
      if (state.activeTab === "policy") await loadPolicy();
    } catch (e) {
      if (state.user) showToast(e.message, true);
    } finally {
      state.refreshing = false;
    }
  }

  function renderOverview(ov) {
    const h = ov.health || {};
    const k = ov.kpis || {};

    const pill = $("daemon-pill");
    if (h.service_active) {
      pill.className = "status-pill";
      pill.innerHTML = `<span class="pulse-dot"></span> Daemon AKTİF (PID ${h.main_pid || "-"} • ${(h.defense_mode || "").toUpperCase()})`;
    } else if (!h.is_linux) {
      pill.className = "status-pill warn";
      pill.innerHTML = `<span class="pulse-dot"></span> Yerel Geliştirme (${esc(h.platform)})`;
    } else {
      pill.className = "status-pill warn";
      pill.innerHTML = `<span class="pulse-dot"></span> Servis: ${esc(h.service_state)}`;
    }

    $("health-subtitle").textContent =
      `RAM: ${h.ram_mb} MB (<512 MB) • CPU: ${h.cpu_quota} • auditd: ${h.auditd_state} • Wazuh: ${h.wazuh_state}`;
    $("health-ram-meta").textContent = `RAM: ${h.ram_mb} MB`;
    $("sla-pill").textContent = `Medyan SLA: ${k.median_latency_ms} ms (${k.sla_pass_pct}%)`;

    $("kpi-sessions").textContent = k.active_sessions ?? 0;
    $("kpi-profiles").textContent = `${k.live_sessions ?? 0} canlı PID • ${k.enrolled_profiles ?? 0} profil`;
    $("kpi-kills").textContent = k.terminations ?? 0;
    $("kpi-warns").textContent = `${k.warnings ?? 0} sarı/turuncu uyarı`;
    $("kpi-blocked").textContent = k.blocked_ip_count ?? 0;
    $("kpi-events").textContent = k.total_events ?? 0;
    $("kpi-sla").textContent = `%${k.sla_pass_pct ?? 100} <500ms`;

    // Multi-user active sessions table (diff-guarded so 5s refresh never detaches Kes button mid-click)
    const isEng = state.user && state.user.role === "engineer";
    const tbody = $("sessions-tbody");
    const sessions = ov.sessions || [];
    const nextSessionsKey = JSON.stringify({ isEng, sessions });
    if (nextSessionsKey !== state.lastSessionsKey) {
      state.lastSessionsKey = nextSessionsKey;
      if (!sessions.length) {
        tbody.innerHTML = `<tr><td colspan="8" style="color:#64748B; text-align:center; padding:18px;">Henüz canlı SSH oturumu kaydedilmedi.</td></tr>`;
      } else {
        tbody.innerHTML = sessions.map((s) => {
          const riskColor = s.risk_score >= 0.75 ? "#EF4444" : (s.risk_score >= 0.55 ? "#F59E0B" : "#10B981");
          const aliveBadge = s.pid_alive === true
            ? `<span class="badge badge-ALLOW">CANLI</span>`
            : (s.pid_alive === false ? `<span style="color:#64748B; font-size:11px;">Kapalı</span>` : `<span style="color:#64748B; font-size:11px;">Seri ${s.streak ?? 0}</span>`);
          const killBtn = s.pid_alive === false
            ? `<span style="color:#475569; font-size:11px;">—</span>`
            : `<button type="button" class="btn btn-danger btn-sm btn-kill-sess" data-sid="${esc(s.session_id)}" data-user="${esc(s.user)}" data-ip="${esc(s.src_ip)}" ${isEng ? "" : "disabled"}>Kes</button>`;
          return `<tr class="clickable" data-sid="${esc(s.session_id)}">
            <td><code>${esc(s.session_id)}</code></td>
            <td><strong>${esc(s.user)}</strong> <span style="color:#64748B; font-size:11px;">(${esc(s.profile)})</span></td>
            <td>${esc(s.src_ip)}</td>
            <td><strong style="color:${riskColor}">${Number(s.risk_score).toFixed(3)}</strong> <span style="color:#64748B;">/ ${Number(s.ema_risk).toFixed(2)}</span></td>
            <td>${aliveBadge}</td>
            <td>${badgeHtml(s.action_taken)}</td>
            <td>${Number(s.latency_ms).toFixed(1)} ms</td>
            <td>${killBtn}</td>
          </tr>`;
        }).join("");
      }
    }

    // Populate session selector for Screen 3
    const sel = $("session-select");
    const prev = state.selectedSession || sel.value;
    sel.innerHTML = sessions.length
      ? sessions.map((s) => `<option value="${esc(s.session_id)}">${esc(s.session_id)} — ${esc(s.user)} (${esc(s.src_ip)})</option>`).join("")
      : `<option value="">Oturum yok</option>`;
    if (prev && sessions.some((s) => s.session_id === prev)) {
      sel.value = prev;
      state.selectedSession = prev;
    } else if (sessions.length) {
      state.selectedSession = sessions[0].session_id;
      sel.value = state.selectedSession;
    }

    // Live Event Feed
    const feed = $("live-feed");
    const recent = (ov.recent_events || []).slice(0, 20);
    feed.innerHTML = recent.length
      ? recent.map((e) => {
          const act = e.action_taken || "ALLOW";
          const cls = (act === "TERMINATE_SESSION" || act === "ISOLATE_IP") ? "danger" : (act === "ALLOW" ? "" : "warn");
          return `<div class="feed-item ${cls}">
            <div>
              <div><strong>${esc(e.user)}</strong> <span style="color:#64748B;">(${esc(e.src_ip)})</span> ${badgeHtml(act)}</div>
              <div style="color:#64748B; font-size:11px;">Risk: ${Number(e.risk_score).toFixed(3)} • Rule ${e.wazuh_rule_id} • ${esc((e.timestamp || "").slice(11, 19))}</div>
            </div>
            <div style="color:#38BDF8; font-weight:700; font-size:11.5px;">${Number(e.latency_ms).toFixed(1)} ms</div>
          </div>`;
        }).join("")
      : `<div style="color:#64748B; text-align:center; padding:24px;">Olay akışı bekleniyor...</div>`;

    // Hourly Chart (SVG)
    renderHourlyChart(ov.hourly_series || []);

    // Defense Ladder Counts & Firewall Tables
    const ac = ov.action_counts || {};
    ["ALLOW", "AUDIT_INCREASE", "RATE_LIMIT", "TERMINATE_SESSION", "ISOLATE_IP"].forEach((kName) => {
      const el = $(`cnt-${kName}`);
      if (el) el.textContent = ac[kName] || 0;
    });
    renderFirewall(ov.firewall || {});
    renderProfiles(ov.profiles || []);
  }

  function renderHourlyChart(series) {
    const svg = $("hourly-chart");
    if (!series.length) {
      svg.innerHTML = `<text x="340" y="64" text-anchor="middle" fill="#64748B" font-size="12">Henüz saatlik veri yok</text>`;
      return;
    }
    const maxTotal = Math.max(1, ...series.map((d) => d.allow + d.warn + d.critical));
    const colW = 620 / series.length;
    let html = "";
    series.forEach((d, idx) => {
      const x = 30 + idx * colW + colW * 0.2;
      const w = Math.max(18, colW * 0.6);
      const hAllow = (d.allow / maxTotal) * 86;
      const hWarn = (d.warn / maxTotal) * 86;
      const hCrit = (d.critical / maxTotal) * 86;
      let y = 96;
      if (hAllow > 0) { y -= hAllow; html += `<rect x="${x}" y="${y}" width="${w}" height="${hAllow}" fill="#10B981" rx="2"/>`; }
      if (hWarn > 0) { y -= hWarn; html += `<rect x="${x}" y="${y}" width="${w}" height="${hWarn}" fill="#F59E0B" rx="2"/>`; }
      if (hCrit > 0) { y -= hCrit; html += `<rect x="${x}" y="${y}" width="${w}" height="${hCrit}" fill="#EF4444" rx="2"/>`; }
      html += `<text x="${x + w / 2}" y="112" text-anchor="middle" fill="#94A3B8" font-size="10">${esc(d.hour)}</text>`;
    });
    svg.innerHTML = html;
  }

  async function loadBiometricTrace() {
    const sid = $("session-select").value || state.selectedSession;
    if (!sid) return;
    state.selectedSession = sid;
    const data = await api(`/api/sessions/${encodeURIComponent(sid)}?limit=80`);
    const evs = data.events || [];
    $("bio-trace-count").textContent = `${evs.length} analiz kaydı`;

    if (evs.length) {
      const last = evs[evs.length - 1];
      const extra = last.extra || {};
      const r = Number(last.risk_score || 0);
      const rEl = $("bio-risk-val");
      rEl.textContent = r.toFixed(3);
      rEl.style.color = r >= 0.75 ? "#EF4444" : (r >= 0.55 ? "#F59E0B" : "#10B981");
      $("bio-user-meta").textContent = `${last.user} (${extra.profile || "default"}) • ${last.src_ip}`;
      $("bio-ema-meta").textContent = `EMA: ${Number(extra.ema_risk ?? r).toFixed(3)} • Seri: ${extra.streak ?? 0}`;
      $("bio-action-meta").innerHTML = `${badgeHtml(last.action_taken)} <span style="margin-left:6px; color:#38BDF8;">${Number(last.latency_ms).toFixed(1)} ms</span>`;
    }

    renderBiometricWave(evs);

    $("bio-trace-tbody").innerHTML = [...evs].reverse().map((e) => {
      const ex = e.extra || {};
      return `<tr>
        <td>${esc((e.timestamp || "").slice(11, 19))}</td>
        <td>${ex.flight_time_ms != null ? `${Number(ex.flight_time_ms).toFixed(1)} ms` : "-"}</td>
        <td><strong>${Number(e.risk_score).toFixed(3)}</strong></td>
        <td>${Number(ex.ema_risk ?? e.risk_score).toFixed(3)}</td>
        <td>${ex.streak ?? 0}</td>
        <td>${ex.context_score != null ? Number(ex.context_score).toFixed(2) : "-"}</td>
        <td>${badgeHtml(e.action_taken)}</td>
        <td>${Number(e.latency_ms).toFixed(1)} ms</td>
      </tr>`;
    }).join("");
  }

  async function manualKillSession(sid, user = "", srcIp = "-") {
    if (!sid) return;
    try {
      const res = await api(`/api/sessions/${encodeURIComponent(sid)}/terminate`, {
        method: "POST",
        body: JSON.stringify({ user, src_ip: srcIp }),
      });
      showToast(`${sid} oturumuna cerrahi SIGKILL gönderildi (${res.latency_ms} ms).`);
      refreshAll();
    } catch (ex) {
      showToast(ex.message, true);
    }
  }

  function renderBiometricWave(evs) {
    const svg = $("bio-wave-svg");
    const ps = (state.overview && state.overview.policy_summary) || {};
    const thresh = Number(ps.anomaly_threshold ?? 0.75);
    const pauseMs = Number(ps.thinking_pause_ms ?? 2000);
    const capMs = Number(ps.thinking_pause_cap_ms ?? 1200);
    const capEl = $("bio-threshold-caption");
    if (capEl) {
      capEl.textContent = `Canlı Eşik Çizgisi: ${thresh.toFixed(2)} • Düşünme Molası Tavanı: ${pauseMs}ms → ${capMs}ms`;
    }
    if (!evs.length) {
      svg.innerHTML = `<text x="460" y="110" text-anchor="middle" fill="#64748B" font-size="13">Seçili oturum için analiz kaydı yok</text>`;
      return;
    }
    const W = 880, H = 180, ox = 25, oy = 15;
    const step = evs.length > 1 ? W / (evs.length - 1) : W;
    const threshY = oy + (1 - thresh) * H;

    let bars = "";
    let dots = "";
    const riskPts = [];
    const emaPts = [];
    evs.forEach((e, i) => {
      const x = ox + i * step;
      const risk = Math.max(0, Math.min(1, Number(e.risk_score || 0)));
      const ema = Math.max(0, Math.min(1, Number((e.extra || {}).ema_risk ?? risk)));
      const flight = Math.min(1500, Number((e.extra || {}).flight_time_ms || 0));
      const ry = oy + (1 - risk) * H;
      riskPts.push(`${x.toFixed(1)},${ry.toFixed(1)}`);
      emaPts.push(`${x.toFixed(1)},${(oy + (1 - ema) * H).toFixed(1)}`);
      if (flight > 0) {
        const bh = (flight / 1500) * (H * 0.55);
        bars += `<rect x="${(x - 3).toFixed(1)}" y="${(oy + H - bh).toFixed(1)}" width="6" height="${bh.toFixed(1)}" fill="rgba(249,115,22,0.28)" rx="1"/>`;
      }
      const dotColor = risk >= thresh ? "#EF4444" : "#10B981";
      dots += `<circle cx="${x.toFixed(1)}" cy="${ry.toFixed(1)}" r="3.2" fill="${dotColor}"><title>#${i + 1} | Risk: ${risk.toFixed(3)} | EMA: ${ema.toFixed(3)} | Flight: ${flight.toFixed(0)}ms | ${esc(e.action_taken)}</title></circle>`;
    });

    svg.innerHTML = `
      <line x1="${ox}" y1="${oy}" x2="${ox + W}" y2="${oy}" stroke="#1F2937" stroke-width="1"/>
      <line x1="${ox}" y1="${oy + H/2}" x2="${ox + W}" y2="${oy + H/2}" stroke="#1F2937" stroke-width="1"/>
      <line x1="${ox}" y1="${oy + H}" x2="${ox + W}" y2="${oy + H}" stroke="#334155" stroke-width="1"/>
      <line x1="${ox}" y1="${threshY}" x2="${ox + W}" y2="${threshY}" stroke="#EF4444" stroke-dasharray="6,4" stroke-width="1.2"/>
      <text x="${ox + 4}" y="${threshY - 4}" fill="#FCA5A5" font-size="10">Canlı Anomali Eşiği (${thresh.toFixed(2)})</text>
      ${bars}
      <polyline points="${emaPts.join(" ")}" fill="none" stroke="#38BDF8" stroke-width="2.2"/>
      <polyline points="${riskPts.join(" ")}" fill="none" stroke="#EF4444" stroke-width="2.4"/>
      ${dots}
    `;
  }

  function renderFirewall(fw) {
    const isEng = state.user && state.user.role === "engineer";
    const blocked = fw.blocked_ips || [];
    $("blocked-ips-tbody").innerHTML = blocked.length
      ? blocked.map((ip) => `<tr>
          <td><code>${esc(ip)}</code></td>
          <td>${esc(fw.chain || "INSIDER_DEFENSE")}</td>
          <td><button class="btn btn-success btn-sm btn-unblock" data-ip="${esc(ip)}" ${isEng ? "" : "disabled"}>Engeli Kaldır</button></td>
        </tr>`).join("")
      : `<tr><td colspan="3" style="color:#64748B; text-align:center; padding:16px;">Aktif bloklu IP yok (Temiz).</td></tr>`;

    $("blocked-ips-tbody").querySelectorAll(".btn-unblock").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          const res = await api("/api/firewall/unblock", { method: "POST", body: JSON.stringify({ ip: btn.dataset.ip }) });
          renderFirewall(res.firewall);
          showToast(`${btn.dataset.ip} engeli kaldırıldı.`);
        } catch (e) { showToast(e.message, true); }
      });
    });

    const wl = fw.whitelist_ips || [];
    $("whitelist-tbody").innerHTML = wl.map((ip) => {
      const protectedLoopback = ip === "127.0.0.1" || ip === "::1";
      return `<tr>
        <td><code>${esc(ip)}</code></td>
        <td><span class="badge badge-ALLOW">Korunuyor</span></td>
        <td>${protectedLoopback ? `<span style="color:#64748B; font-size:11px;">Sistem Sabit</span>` :
          `<button class="btn btn-danger btn-sm btn-wl-rm" data-ip="${esc(ip)}" ${isEng ? "" : "disabled"}>Kaldır</button>`}</td>
      </tr>`;
    }).join("");

    $("whitelist-tbody").querySelectorAll(".btn-wl-rm").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          const res = await api("/api/firewall/whitelist/remove", { method: "POST", body: JSON.stringify({ ip: btn.dataset.ip }) });
          renderFirewall(res.firewall);
          showToast(`${btn.dataset.ip} beyaz listeden çıkarıldı.`);
        } catch (e) { showToast(e.message, true); }
      });
    });
  }

  async function loadSiemEvents() {
    const action = $("siem-action-filter").value;
    const q = $("siem-search").value.trim();
    const qs = new URLSearchParams({ limit: "150" });
    if (action) qs.set("action", action);
    if (q) qs.set("query", q);
    const data = await api(`/api/siem/events?${qs.toString()}`);
    state.siemEvents = data.events || [];
    $("siem-file-path").textContent = data.alerts_file || "alerts.json";

    const tbody = $("siem-tbody");
    tbody.innerHTML = state.siemEvents.length
      ? state.siemEvents.map((e, idx) => `<tr class="clickable" data-idx="${idx}">
          <td><code>${e.wazuh_rule_id}</code></td>
          <td>Lv.${e.wazuh_level}</td>
          <td><strong>${esc(e.user)}</strong></td>
          <td>${esc(e.src_ip)}</td>
          <td>${Number(e.risk_score).toFixed(3)}</td>
          <td>${badgeHtml(e.action_taken)}</td>
          <td>${(e.mitre_ids || []).map((m) => `<code>${esc(m)}</code>`).join(" ") || "-"}</td>
        </tr>`).join("")
      : `<tr><td colspan="7" style="color:#64748B; text-align:center; padding:18px;">Filtreye uyan SIEM olayı yok.</td></tr>`;

    tbody.querySelectorAll("tr[data-idx]").forEach((tr) => {
      tr.addEventListener("click", () => {
        tbody.querySelectorAll("tr").forEach((r) => r.classList.remove("row-selected"));
        tr.classList.add("row-selected");
        const ev = state.siemEvents[Number(tr.dataset.idx)];
        $("siem-json-pre").textContent = JSON.stringify(ev, null, 2);
      });
    });
    if (state.siemEvents.length) {
      $("siem-json-pre").textContent = JSON.stringify(state.siemEvents[0], null, 2);
    }

    const native = data.wazuh_native || [];
    $("wazuh-native-count").textContent = `${native.length} canlı alarm`;
    $("wazuh-native-list").innerHTML = native.length
      ? native.map((n) => `<div class="feed-item ${n.level >= 12 ? "danger" : (n.level >= 8 ? "warn" : "")}">
          <div>
            <div><code>Rule ${esc(n.rule_id)}</code> (Lv.${n.level}) — ${esc(n.description)}</div>
            <div style="color:#64748B; font-size:11px;">MITRE: ${(n.mitre || []).join(", ") || "-"} • ${esc((n.timestamp || "").slice(0, 19))}</div>
          </div>
        </div>`).join("")
      : `<div style="color:#64748B; font-size:11.5px; padding:10px;">/var/ossec/logs/alerts/alerts.json üzerinde 100200+ alarm bekleniyor.</div>`;
  }

  function renderProfiles(profiles) {
    $("profiles-tbody").innerHTML = profiles.length
      ? profiles.map((p) => `<tr>
          <td><strong>${esc(p.username)}</strong></td>
          <td><code>${p.size_kb} KB</code></td>
          <td>${p.key_count ?? "-"}</td>
          <td>${p.mean_flight_ms != null ? `${p.mean_flight_ms} ms` : "-"}</td>
          <td>${esc(p.updated_at)}</td>
        </tr>`).join("")
      : `<tr><td colspan="5" style="color:#64748B; text-align:center; padding:16px;">Henüz kişisel .npz profili yok.</td></tr>`;
  }

  async function loadPolicy() {
    const data = await api("/api/policy");
    const cfg = data.config || {};
    const sys = cfg.system || {};
    const fe = cfg.feature_extraction || {};
    const mod = cfg.model || {};
    const rl = cfg.reinforcement_learning || {};
    const fw = cfg.firewall || {};

    $("pol-mode").value = sys.defense_mode || "autonomous";
    $("pol-unenrolled").value = sys.unenrolled_policy || "monitor";
    $("pol-anom").value = mod.anomaly_threshold ?? 0.75;
    $("pol-term").value = rl.terminate_threshold ?? 0.80;
    $("pol-streak").value = rl.min_streak_for_terminate ?? 3;
    $("pol-pause").value = fe.thinking_pause_ms ?? 2000;
    $("pol-ttl").value = fw.block_duration_minutes ?? 15;
    syncSliderLabels();
    renderProfiles(data.profiles || []);
  }

  function syncSliderLabels() {
    $("val-anom").textContent = Number($("pol-anom").value).toFixed(2);
    $("val-term").textContent = Number($("pol-term").value).toFixed(2);
    $("val-streak").textContent = `${$("pol-streak").value} tuş`;
    $("val-pause").textContent = `${$("pol-pause").value} ms`;
    $("val-ttl").textContent = `${$("pol-ttl").value} dk`;
  }

  function switchTab(tabName) {
    state.activeTab = tabName;
    document.querySelectorAll(".nav-btn").forEach((b) => b.classList.toggle("active", b.dataset.tab === tabName));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("hidden", p.id !== `tab-${tabName}`));
    if (tabName === "biometrics") loadBiometricTrace().catch(() => {});
    if (tabName === "siem") loadSiemEvents().catch(() => {});
    if (tabName === "policy") loadPolicy().catch(() => {});
  }

  // ===== EVENT WIRING =====
  document.querySelectorAll(".role-tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".role-tab").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      $("login-user").value = btn.dataset.preset;
    });
  });

  $("login-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const err = $("login-error");
    err.classList.add("hidden");
    try {
      const res = await api("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({ username: $("login-user").value, password: $("login-pass").value }),
      });
      $("login-pass").value = "";
      enterApp(res.user);
    } catch (ex) {
      err.textContent = ex.message;
      err.classList.remove("hidden");
    }
  });

  $("btn-logout").addEventListener("click", async () => {
    await fetch("/api/auth/logout", { method: "POST", credentials: "same-origin" });
    enterLogin();
  });

  $("btn-refresh").addEventListener("click", () => { state.lastSessionsKey = ""; refreshAll(); });
  $("sessions-tbody").addEventListener("click", async (ev) => {
    const killBtn = ev.target.closest(".btn-kill-sess");
    if (killBtn && !killBtn.disabled) {
      ev.stopPropagation();
      await manualKillSession(killBtn.dataset.sid, killBtn.dataset.user, killBtn.dataset.ip);
      return;
    }
    const tr = ev.target.closest("tr[data-sid]");
    if (tr) {
      state.selectedSession = tr.dataset.sid;
      switchTab("biometrics");
    }
  });
  $("btn-bio-kill").addEventListener("click", () => {
    const sid = $("session-select").value || state.selectedSession;
    const sess = ((state.overview && state.overview.sessions) || []).find((s) => s.session_id === sid);
    manualKillSession(sid, sess ? sess.user : "", sess ? sess.src_ip : "-");
  });
  document.querySelectorAll(".nav-btn").forEach((b) => b.addEventListener("click", () => switchTab(b.dataset.tab)));
  $("session-select").addEventListener("change", () => loadBiometricTrace().catch(() => {}));
  $("siem-action-filter").addEventListener("change", () => loadSiemEvents().catch(() => {}));
  $("siem-search").addEventListener("input", () => loadSiemEvents().catch(() => {}));

  ["pol-anom", "pol-term", "pol-streak", "pol-pause", "pol-ttl"].forEach((id) => {
    $(id).addEventListener("input", syncSliderLabels);
  });

  $("form-block-ip").addEventListener("submit", async (e) => {
    e.preventDefault();
    const ip = $("input-block-ip").value.trim();
    if (!ip) return;
    try {
      const res = await api("/api/firewall/block", { method: "POST", body: JSON.stringify({ ip }) });
      $("input-block-ip").value = "";
      renderFirewall(res.firewall);
      showToast(`${ip} iptables INSIDER_DEFENSE zincirinde bloklandı.`);
    } catch (ex) { showToast(ex.message, true); }
  });

  $("btn-unblock-all").addEventListener("click", async () => {
    try {
      const res = await api("/api/firewall/unblock-all", { method: "POST" });
      renderFirewall(res.firewall);
      showToast("Tüm IP karantina kuralları temizlendi.");
    } catch (ex) { showToast(ex.message, true); }
  });

  $("form-wl-ip").addEventListener("submit", async (e) => {
    e.preventDefault();
    const ip = $("input-wl-ip").value.trim();
    if (!ip) return;
    try {
      const res = await api("/api/firewall/whitelist/add", { method: "POST", body: JSON.stringify({ ip }) });
      $("input-wl-ip").value = "";
      renderFirewall(res.firewall);
      showToast(`${ip} yönetici beyaz listesine eklendi (2 sn hot-reload).`);
    } catch (ex) { showToast(ex.message, true); }
  });

  $("policy-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await api("/api/policy", {
        method: "PUT",
        body: JSON.stringify({
          defense_mode: $("pol-mode").value,
          unenrolled_policy: $("pol-unenrolled").value,
          anomaly_threshold: Number($("pol-anom").value),
          terminate_threshold: Number($("pol-term").value),
          min_streak_for_terminate: Number($("pol-streak").value),
          thinking_pause_ms: Number($("pol-pause").value),
          block_duration_minutes: Number($("pol-ttl").value),
        }),
      });
      showToast(res.message || "Politika kaydedildi.");
      refreshAll();
    } catch (ex) { showToast(ex.message, true); }
  });

  // Boot: Check existing session cookie
  api("/api/auth/me")
    .then((res) => enterApp(res.user))
    .catch(() => enterLogin());
})();
