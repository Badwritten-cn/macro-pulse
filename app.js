(() => {
  const CATEGORY_META = [
    { id: "equities", code: "EQTY", title: "全球股指与波动率" },
    { id: "commodities", code: "CMDTY", title: "黄金、大宗商品与加密" },
    { id: "fx", code: "FX", title: "汇率与美元" },
    { id: "rates", code: "RATES", title: "美债收益率与中资利率" },
    { id: "cn_macro", code: "CN", title: "国内宏观经济指标" },
  ];

  const TICKER_IDS = ["sh000001", "hkHSI", "usSP500", "usIXIC", "xau", "usdcnh", "dxy", "us10y"];
  const TICKER_SYMS = {
    sh000001: "SHCOMP",
    hkHSI: "HSI",
    usSP500: "SPX",
    usIXIC: "IXIC",
    xau: "XAU",
    usdcnh: "USDCNH",
    dxy: "DXY",
    us10y: "US10Y",
  };

  const TIER_ICONS = {
    official: "✅",
    cross_checked: "🟡",
    conflict: "🔴",
    single_source: "🟠",
    unavailable: "⚪",
    media: "🟡",
  };

  let state = {
    data: null,
    tier: "all",
    newsFilter: "all",
    lessonIdx: 0,
    view: localStorage.getItem("macro-view") || "cards",
    query: "",
    newsExpanded: false,
  };

  function escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatNumber(val, decimals) {
    if (val === null || val === undefined || Number.isNaN(Number(val))) return "--";
    return Number(val).toLocaleString("en-US", {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    });
  }

  function getDirection(m) {
    const v = m.pct !== null && m.pct !== undefined ? m.pct : m.change;
    if (v === null || v === undefined || v === 0) return "flat";
    return v > 0 ? "up" : "down";
  }

  function formatDelta(m) {
    if (m.pct !== null && m.pct !== undefined) {
      const arrow = m.pct > 0 ? "▲ +" : m.pct < 0 ? "▼ " : "";
      const cls = m.pct > 0 ? "delta-up" : m.pct < 0 ? "delta-down" : "delta-flat";
      return `<span class="delta ${cls}">${arrow}${m.pct.toFixed(2)}%</span>`;
    }
    if (m.change !== null && m.change !== undefined) {
      const arrow = m.change > 0 ? "▲ +" : m.change < 0 ? "▼ " : "";
      const cls = m.change > 0 ? "delta-up" : m.change < 0 ? "delta-down" : "delta-flat";
      return `<span class="delta ${cls}">${arrow}${m.change}</span>`;
    }
    return `<span class="delta delta-flat">--</span>`;
  }

  function renderSparkline(points, dir, uid) {
    if (!Array.isArray(points) || points.length < 2) return "";
    const min = Math.min(...points);
    const max = Math.max(...points);
    const span = max - min || 1;
    const w = 220;
    const h = 24;
    const coords = points.map((v, i) => {
      const x = (i / (points.length - 1)) * (w - 6) + 2;
      const y = h - 3 - ((v - min) / span) * (h - 6);
      return [x, y];
    });
    const linePts = coords.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
    const areaPts = `${coords[0][0].toFixed(1)},${h} ${linePts} ${coords[coords.length - 1][0].toFixed(1)},${h}`;
    const [lastX, lastY] = coords[coords.length - 1];
    const stroke = dir === "up" ? "var(--up)" : dir === "down" ? "var(--down)" : "var(--amber)";
    const gradId = `sg-${uid}`;

    return `
      <div class="sparkline-wrap" title="近期走势（${points.length} 个观测点）">
        <svg viewBox="0 0 ${w} ${h}" width="100%" height="${h}" preserveAspectRatio="none">
          <defs>
            <linearGradient id="${gradId}" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="${stroke}" stop-opacity="0.24" />
              <stop offset="100%" stop-color="${stroke}" stop-opacity="0.0" />
            </linearGradient>
          </defs>
          <polygon fill="url(#${gradId})" points="${areaPts}" />
          <polyline fill="none" stroke="${stroke}" stroke-width="1.6" stroke-linejoin="round" points="${linePts}" />
          <circle cx="${lastX.toFixed(1)}" cy="${lastY.toFixed(1)}" r="2.3" fill="${stroke}" />
        </svg>
      </div>
    `;
  }

  function renderTicker() {
    const strip = document.getElementById("tickerStrip");
    const byId = Object.fromEntries((state.data?.metrics || []).map((m) => [m.id, m]));
    const html = TICKER_IDS.map((id) => {
      const m = byId[id];
      if (!m || m.value === null || m.value === undefined) return "";
      const dir = getDirection(m);
      const chgText =
        m.pct !== null && m.pct !== undefined
          ? `${m.pct > 0 ? "+" : ""}${m.pct.toFixed(2)}%`
          : m.change !== null && m.change !== undefined
          ? `${m.change > 0 ? "+" : ""}${m.change}`
          : "";
      const unitSuffix = m.unit === "%" ? "%" : "";
      return `
        <a class="ticker-item" href="#metric-${escapeHtml(id)}" data-jump="${escapeHtml(id)}" title="${escapeHtml(m.name)}">
          <span class="ticker-sym">${escapeHtml(TICKER_SYMS[id] || m.name)}</span>
          <span class="ticker-val">${formatNumber(m.value, m.decimals)}${unitSuffix}</span>
          ${chgText ? `<span class="ticker-chg ${dir}">${escapeHtml(chgText)}</span>` : ""}
        </a>
      `;
    }).join("");
    strip.innerHTML = html || `<span class="ticker-loading">NO DATA</span>`;

    strip.querySelectorAll("[data-jump]").forEach((el) => {
      el.addEventListener("click", (e) => {
        const target = document.getElementById(`metric-${el.dataset.jump}`);
        if (target) {
          e.preventDefault();
          target.scrollIntoView({ behavior: "smooth", block: "center" });
          target.classList.add("is-highlight");
          setTimeout(() => target.classList.remove("is-highlight"), 1500);
        }
      });
    });
  }

  function renderCard(m) {
    const icon = TIER_ICONS[m.tier] || "";
    const dir = getDirection(m);
    const sourcesHtml = (m.sources || [])
      .map((s) => {
        const valText = s.value !== undefined && s.value !== null ? ` (${formatNumber(s.value, m.decimals)})` : "";
        return `<a class="source-link" href="${escapeHtml(s.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(s.name)}${valText} ↗</a>`;
      })
      .join("");

    const conflictHtml =
      m.tier === "conflict"
        ? `<div class="conflict-box">⚠️ ${escapeHtml(m.cross_check?.detail || "双源存在偏差，请核对下方来源")}</div>`
        : m.tier === "cross_checked" && m.cross_check?.detail
        ? `<div class="card-meta-row"><span>CROSS-CHECK</span><span class="mono">${escapeHtml(m.cross_check.detail)}</span></div>`
        : "";

    return `
      <article id="metric-${escapeHtml(m.id)}" class="card ${m.tier === "conflict" ? "is-conflict" : ""}" data-tier="${escapeHtml(m.tier)}">
        <div class="card-top">
          <div class="card-name">${escapeHtml(m.name)}</div>
          <span class="badge badge-${escapeHtml(m.tier)}">${icon} ${escapeHtml(m.tier_label)}</span>
        </div>
        <div class="card-main">
          <div>
            <span class="card-value">${formatNumber(m.value, m.decimals)}</span>
            <span class="card-unit">${escapeHtml(m.unit)}</span>
          </div>
          ${formatDelta(m)}
        </div>
        ${renderSparkline(m.sparkline, dir, escapeHtml(m.id))}
        ${conflictHtml}
        <div class="card-meta">
          <div class="card-meta-row">
            <span>AS OF</span>
            <span class="mono">${escapeHtml(m.as_of || "--")}</span>
          </div>
          <div class="source-links">${sourcesHtml || "<span>NO SOURCE</span>"}</div>
        </div>
      </article>
    `;
  }

  function renderTable(metrics) {
    const rows = metrics
      .map((m) => {
        const icon = TIER_ICONS[m.tier] || "";
        const srcLinks = (m.sources || [])
          .map((s) => `<a class="source-link" href="${escapeHtml(s.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(s.name)} ↗</a>`)
          .join(" · ");
        return `
          <tr id="metric-${escapeHtml(m.id)}">
            <td><strong>${escapeHtml(m.name)}</strong></td>
            <td class="num">${formatNumber(m.value, m.decimals)} <span class="card-unit">${escapeHtml(m.unit)}</span></td>
            <td>${formatDelta(m)}</td>
            <td><span class="badge badge-${escapeHtml(m.tier)}">${icon} ${escapeHtml(m.tier_label)}</span></td>
            <td class="mono">${escapeHtml(m.as_of || "--")}</td>
            <td>${srcLinks || "--"}</td>
          </tr>
        `;
      })
      .join("");

    return `
      <div class="table-wrap">
        <table class="metrics-table">
          <thead>
            <tr>
              <th>INSTRUMENT</th>
              <th style="text-align:right">LAST</th>
              <th>CHG</th>
              <th>TIER</th>
              <th>AS OF</th>
              <th>VERIFIED SOURCE</th>
            </tr>
          </thead>
          <tbody>${rows}</tbody>
        </table>
      </div>
    `;
  }

  function renderSections() {
    const root = document.getElementById("sectionsRoot");
    const metrics = state.data?.metrics || [];
    const q = state.query.trim().toLowerCase();
    const filtered = metrics.filter((m) => {
      if (state.tier !== "all" && m.tier !== state.tier) return false;
      if (!q) return true;
      const hay = `${m.name} ${m.id} ${m.note || ""} ${(m.sources || []).map((s) => s.name).join(" ")}`.toLowerCase();
      return hay.includes(q);
    });

    if (!filtered.length) {
      root.innerHTML = `<div class="loading-state mono">NO MATCHING INSTRUMENTS</div>`;
      return;
    }

    if (state.view === "table") {
      root.innerHTML = renderTable(filtered);
      return;
    }

    const html = CATEGORY_META.map((cat) => {
      const items = filtered.filter((m) => m.category === cat.id);
      if (!items.length) return "";
      return `
        <section id="cat-${escapeHtml(cat.id)}" class="category-block">
          <div class="category-head">
            <h2><span class="fn-code">${escapeHtml(cat.code)}</span> ${escapeHtml(cat.title)}</h2>
            <span class="mono dim">${items.length} ITEMS</span>
          </div>
          <div class="cards-grid">
            ${items.map(renderCard).join("")}
          </div>
        </section>
      `;
    }).join("");

    root.innerHTML = html;
  }

  function renderLesson() {
    const dl = state.data?.daily_lesson;
    const panel = document.getElementById("lessonPanel");
    if (!dl || !dl.catalog || !dl.catalog.length) {
      panel?.classList.add("hidden");
      return;
    }
    const total = dl.catalog.length;
    const idx = ((state.lessonIdx % total) + total) % total;
    const lesson = dl.catalog[idx];
    const isToday = idx === dl.today_index;

    document.getElementById("lessonCategory").textContent = lesson.category || "货币金融学";
    document.getElementById("lessonDate").textContent = isToday ? `${dl.date} · TODAY` : `ARCHIVE (${idx + 1}/${total})`;
    document.getElementById("lessonHeading").textContent = lesson.title;
    document.getElementById("lessonCounter").textContent = `${idx + 1}/${total}`;

    const sel = document.getElementById("lessonSelect");
    if (sel && sel.options.length !== total) {
      const groups = new Map();
      dl.catalog.forEach((item, i) => {
        const cat = item.category || "综合";
        if (!groups.has(cat)) groups.set(cat, []);
        groups.get(cat).push({ item, i });
      });
      sel.innerHTML = Array.from(groups.entries())
        .map(([cat, list]) => {
          const opts = list
            .map(({ item, i }) => {
              const shortTitle = item.title.split("：")[0];
              const mark = i === dl.today_index ? "★ " : "";
              return `<option value="${i}">${String(i + 1).padStart(2, "0")}. ${mark}${escapeHtml(shortTitle)}</option>`;
            })
            .join("");
          return `<optgroup label="${escapeHtml(cat)}">${opts}</optgroup>`;
        })
        .join("");
    }
    if (sel) sel.value = String(idx);

    const metricsById = Object.fromEntries((state.data.metrics || []).map((m) => [m.id, m]));
    const chipsHtml = (lesson.related_metrics || [])
      .map((mid) => {
        const m = metricsById[mid];
        if (!m || m.value === null || m.value === undefined) return "";
        const dir = getDirection(m);
        const pctHtml =
          m.pct !== null && m.pct !== undefined
            ? `<span class="${dir === "up" ? "chip-up" : dir === "down" ? "chip-down" : ""}">${m.pct > 0 ? "+" : ""}${m.pct.toFixed(2)}%</span>`
            : "";
        return `<span class="metric-chip">${escapeHtml(m.name)}<strong>${formatNumber(m.value, m.decimals)}${escapeHtml(m.unit)}</strong>${pctHtml}</span>`;
      })
      .filter(Boolean)
      .join("");

    const newsHtml = (lesson.related_news || [])
      .map(
        (n) =>
          `<a class="source-link" href="${escapeHtml(n.url)}" target="_blank" rel="noopener noreferrer">[${escapeHtml(n.agency)}] ${escapeHtml(n.title)} ↗</a>`
      )
      .join("");

    document.getElementById("lessonBody").innerHTML = `
      ${lesson.formula ? `<div class="lesson-formula">FORMULA :: ${escapeHtml(lesson.formula)}</div>` : ""}
      <div class="lesson-grid">
        <div class="lesson-box">
          <h3>01 // 【点】核心概念</h3>
          <p>${escapeHtml(lesson.point)}</p>
        </div>
        <div class="lesson-box">
          <h3>02 // 【线】市场传导链</h3>
          <p>${escapeHtml(lesson.line)}</p>
        </div>
        <div class="lesson-box is-today">
          <h3>03 // 【面】结合今日实测盘面</h3>
          <p>${escapeHtml(lesson.today_analysis)}</p>
          ${chipsHtml ? `<div class="lesson-chips">${chipsHtml}</div>` : ""}
        </div>
      </div>
      <div class="lesson-footer">
        <div><strong class="mono" style="color:var(--amber)">WATCH ::</strong> ${escapeHtml(lesson.watch_signal || "")}</div>
        ${newsHtml ? `<div class="lesson-news-links"><strong class="mono" style="color:var(--amber)">LINKS ::</strong> ${newsHtml}</div>` : ""}
      </div>
    `;
  }

  function renderAnnouncements() {
    const root = document.getElementById("newsList");
    const moreBtn = document.getElementById("newsToggleMore");
    const items = state.data?.announcements || [];
    const f = state.newsFilter;
    const q = state.query.trim().toLowerCase();

    const filtered = items.filter((it) => {
      if (f === "official" && it.tier !== "official") return false;
      if (f === "media" && it.tier !== "media") return false;
      if (f === "CN" && it.country !== "CN") return false;
      if (f === "US" && it.country !== "US") return false;
      if (q) {
        const hay = `${it.title} ${it.agency} ${(it.tags || []).join(" ")}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    if (!filtered.length) {
      root.innerHTML = `<div class="cal-note" style="padding:12px">NO MATCHING WIRE ITEMS</div>`;
      moreBtn.classList.add("hidden");
      return;
    }

    const limit = state.newsExpanded ? filtered.length : 8;
    const visible = filtered.slice(0, limit);

    root.innerHTML = visible
      .map((it) => {
        const icon = TIER_ICONS[it.tier] || "";
        const badgeCls = it.tier === "official" ? "badge-official" : "badge-cross_checked";
        const tagsHtml = (it.tags || []).map((t) => `<span class="news-tag">${escapeHtml(t)}</span>`).join("");
        return `
          <article class="news-item">
            <div class="news-meta">
              <span class="news-time">${escapeHtml(it.published_at || "RECENT")}</span>
              <span class="badge ${badgeCls}">${icon} ${escapeHtml(it.tier_label)}</span>
              <span class="news-agency">${escapeHtml(it.agency)}</span>
            </div>
            <a class="news-title" href="${escapeHtml(it.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(it.title)} ↗</a>
            ${tagsHtml ? `<div class="news-tags">${tagsHtml}</div>` : ""}
          </article>
        `;
      })
      .join("");

    if (filtered.length > 8) {
      moreBtn.classList.remove("hidden");
      moreBtn.textContent = state.newsExpanded ? "COLLAPSE WIRE" : `SHOW ALL ${filtered.length} ITEMS`;
    } else {
      moreBtn.classList.add("hidden");
    }
  }

  function renderCalendar(events) {
    const root = document.getElementById("calendarList");
    if (!events || !events.length) {
      root.innerHTML = `<div class="cal-note">NO SCHEDULED RELEASES IN 30D</div>`;
      return;
    }
    const today = new Date();
    today.setHours(0, 0, 0, 0);

    root.innerHTML = events
      .map((ev) => {
        const d = new Date(`${ev.date}T00:00:00`);
        const diffDays = Math.round((d - today) / 86400000);
        const countdown = diffDays === 0 ? "TODAY" : diffDays === 1 ? "T+1" : diffDays > 1 ? `D-${diffDays}` : "PAST";
        const isSoon = diffDays >= 0 && diffDays <= 3;
        return `
          <div class="cal-item ${isSoon ? "is-soon" : ""}">
            <div class="cal-top">
              <span class="cal-date">${escapeHtml(ev.date)} ${escapeHtml(ev.time_bjt)} BJT</span>
              <span class="cal-tag">${escapeHtml(ev.country)} · ${countdown}</span>
            </div>
            <div class="cal-title">${escapeHtml(ev.title)}</div>
            <div class="cal-note">${escapeHtml(ev.note)}</div>
            <div><a class="source-link" href="${escapeHtml(ev.source_url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(ev.agency)} ↗</a></div>
          </div>
        `;
      })
      .join("");
  }

  function updateFreshness(utcStr) {
    const badge = document.getElementById("freshnessBadge");
    const banner = document.getElementById("alertBanner");
    if (!utcStr) return;
    const ageHours = (Date.now() - new Date(utcStr).getTime()) / 3600000;
    if (ageHours <= 24) {
      badge.className = "status-tag status-ok";
      badge.textContent = ageHours < 1 ? "LIVE <1H" : `SYNC ${ageHours.toFixed(1)}H AGO`;
      banner.classList.add("hidden");
    } else {
      badge.className = "status-tag status-warn";
      badge.textContent = `STALE ${Math.floor(ageHours)}H`;
      banner.textContent = `WARNING :: 当前快照已超过 24 小时未刷新（可能因周末休市或 Actions 未运行），请勿当作实时行情。`;
      banner.classList.remove("hidden");
    }
  }

  function bindControls() {
    document.querySelectorAll(".filter-chip[data-tier]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".filter-chip[data-tier]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.tier = btn.dataset.tier;
        renderSections();
      });
    });

    document.querySelectorAll(".filter-chip[data-news-filter]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".filter-chip[data-news-filter]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.newsFilter = btn.dataset.newsFilter;
        state.newsExpanded = false;
        renderAnnouncements();
      });
    });

    document.querySelectorAll(".view-btn[data-view]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.view === state.view);
      btn.addEventListener("click", () => {
        document.querySelectorAll(".view-btn[data-view]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.view = btn.dataset.view;
        localStorage.setItem("macro-view", state.view);
        renderSections();
      });
    });

    const searchInput = document.getElementById("searchInput");
    searchInput?.addEventListener("input", (e) => {
      state.query = e.target.value || "";
      renderSections();
      renderAnnouncements();
    });

    // Terminal keyboard shortcuts: / to focus search, [ and ] to switch lessons
    document.addEventListener("keydown", (e) => {
      const tag = (e.target && e.target.tagName) || "";
      const typing = tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";
      if (e.key === "/" && !typing) {
        e.preventDefault();
        searchInput?.focus();
      } else if (e.key === "Escape" && document.activeElement === searchInput) {
        searchInput.value = "";
        state.query = "";
        searchInput.blur();
        renderSections();
        renderAnnouncements();
      } else if (e.key === "[" && !typing) {
        state.lessonIdx -= 1;
        renderLesson();
      } else if (e.key === "]" && !typing) {
        state.lessonIdx += 1;
        renderLesson();
      }
    });

    document.getElementById("newsToggleMore")?.addEventListener("click", () => {
      state.newsExpanded = !state.newsExpanded;
      renderAnnouncements();
    });

    document.getElementById("lessonSelect")?.addEventListener("change", (e) => {
      state.lessonIdx = Number(e.target.value);
      renderLesson();
    });
    document.getElementById("lessonToday")?.addEventListener("click", () => {
      state.lessonIdx = state.data?.daily_lesson?.today_index ?? 0;
      renderLesson();
    });
    document.getElementById("lessonPrev")?.addEventListener("click", () => {
      state.lessonIdx -= 1;
      renderLesson();
    });
    document.getElementById("lessonNext")?.addEventListener("click", () => {
      state.lessonIdx += 1;
      renderLesson();
    });

    const toggle = document.getElementById("themeToggle");
    const saved = localStorage.getItem("macro-theme") || "dark";
    document.documentElement.setAttribute("data-theme", saved);
    toggle.textContent = saved === "dark" ? "LIGHT" : "DARK";
    toggle.addEventListener("click", () => {
      const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem("macro-theme", next);
      toggle.textContent = next === "dark" ? "LIGHT" : "DARK";
    });
  }

  async function init() {
    bindControls();
    try {
      const resp = await fetch(`./data/latest.json?t=${Date.now()}`);
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      state.data = data;

      document.getElementById("generatedAt").textContent = data.generated_at_bjt || "--";
      const tc = data.audit?.tier_counts || {};
      document.getElementById("cnt-all").textContent = data.audit?.total_metrics || 0;
      document.getElementById("cnt-official").textContent = tc.official || 0;
      document.getElementById("cnt-cross_checked").textContent = tc.cross_checked || 0;
      document.getElementById("cnt-conflict").textContent = tc.conflict || 0;
      document.getElementById("cnt-single_source").textContent = tc.single_source || 0;

      document.getElementById("auditSummary").textContent =
        `OFF:${tc.official || 0} XCHK:${tc.cross_checked || 0} CONF:${tc.conflict || 0} SGL:${tc.single_source || 0}`;

      state.lessonIdx = data.daily_lesson?.today_index ?? 0;

      updateFreshness(data.generated_at_utc);
      renderTicker();
      renderSections();
      renderLesson();
      renderAnnouncements();
      renderCalendar(data.calendar);
    } catch (err) {
      const banner = document.getElementById("alertBanner");
      banner.textContent = `ERROR :: 读取 data/latest.json 失败 (${err.message})`;
      banner.classList.remove("hidden");
      document.getElementById("sectionsRoot").innerHTML = "";
    }
  }

  init();
})();
