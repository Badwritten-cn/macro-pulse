(() => {
  const CATEGORY_META = [
    { id: "equities", title: "全球股指与波动率" },
    { id: "commodities", title: "黄金、大宗商品与加密" },
    { id: "fx", title: "汇率与美元" },
    { id: "rates", title: "美债收益率与中资利率" },
    { id: "cn_macro", title: "国内宏观经济指标" },
  ];

  const TICKER_IDS = ["sh000001", "hkHSI", "usSP500", "usIXIC", "xau", "usdcnh", "dxy", "us10y"];
  const SHORT_NAMES = {
    sh000001: "上证",
    hkHSI: "恒生",
    usSP500: "标普500",
    usIXIC: "纳指",
    xau: "伦敦金",
    usdcnh: "USDCNH",
    dxy: "DXY",
    us10y: "美债10Y",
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
    const h = 30;
    const coords = points.map((v, i) => {
      const x = (i / (points.length - 1)) * (w - 6) + 2;
      const y = h - 4 - ((v - min) / span) * (h - 8);
      return [x, y];
    });
    const linePts = coords.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
    const areaPts = `${coords[0][0].toFixed(1)},${h} ${linePts} ${coords[coords.length - 1][0].toFixed(1)},${h}`;
    const [lastX, lastY] = coords[coords.length - 1];
    const stroke = dir === "up" ? "var(--up)" : dir === "down" ? "var(--down)" : "var(--accent)";
    const gradId = `sg-${uid}`;

    return `
      <div class="sparkline-wrap" title="近期走势（${points.length} 个观测点）">
        <svg viewBox="0 0 ${w} ${h}" width="100%" height="${h}" preserveAspectRatio="none">
          <defs>
            <linearGradient id="${gradId}" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="${stroke}" stop-opacity="0.28" />
              <stop offset="100%" stop-color="${stroke}" stop-opacity="0.0" />
            </linearGradient>
          </defs>
          <polygon fill="url(#${gradId})" points="${areaPts}" />
          <polyline fill="none" stroke="${stroke}" stroke-width="1.8" stroke-linejoin="round" points="${linePts}" />
          <circle cx="${lastX.toFixed(1)}" cy="${lastY.toFixed(1)}" r="2.6" fill="${stroke}" />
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
        <a class="ticker-item" href="#metric-${escapeHtml(id)}" data-jump="${escapeHtml(id)}">
          <span class="ticker-name">${escapeHtml(SHORT_NAMES[id] || m.name)}</span>
          <span class="ticker-val">${formatNumber(m.value, m.decimals)}${unitSuffix}</span>
          ${chgText ? `<span class="ticker-chg ${dir}">${escapeHtml(chgText)}</span>` : ""}
        </a>
      `;
    }).join("");
    strip.innerHTML = html || `<span class="ticker-loading">暂无核心锚点数据</span>`;

    strip.querySelectorAll("[data-jump]").forEach((el) => {
      el.addEventListener("click", (e) => {
        const target = document.getElementById(`metric-${el.dataset.jump}`);
        if (target) {
          e.preventDefault();
          target.scrollIntoView({ behavior: "smooth", block: "center" });
          target.classList.add("is-highlight");
          setTimeout(() => target.classList.remove("is-highlight"), 1600);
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
        ? `<div class="conflict-box">⚠️ ${escapeHtml(m.cross_check?.detail || "双源存在偏差，请点击下方来源复核")}</div>`
        : m.tier === "cross_checked" && m.cross_check?.detail
        ? `<div class="card-meta-row"><span>交叉校验</span><span>${escapeHtml(m.cross_check.detail)}</span></div>`
        : "";

    return `
      <article id="metric-${escapeHtml(m.id)}" class="card dir-${dir} ${m.tier === "conflict" ? "is-conflict" : ""}" data-tier="${escapeHtml(m.tier)}">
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
            <span>数据口径</span>
            <span>${escapeHtml(m.as_of || "暂缺")}</span>
          </div>
          <div class="source-links">${sourcesHtml || "<span>暂无可用数据源</span>"}</div>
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
            <td>${escapeHtml(m.as_of || "--")}</td>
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
              <th>指标名称</th>
              <th style="text-align:right">最新值</th>
              <th>变动</th>
              <th>验证等级</th>
              <th>数据口径</th>
              <th>权威来源</th>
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
      root.innerHTML = `<div class="loading-state">当前筛选/搜索条件下暂无匹配指标。</div>`;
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
          <div class="category-header">
            <h2>${escapeHtml(cat.title)} <span class="category-count">(${items.length})</span></h2>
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
    document.getElementById("lessonDate").textContent = isToday ? `${dl.date} · 今日主推` : `30 课月度专题库`;
    document.getElementById("lessonHeading").textContent = lesson.title;
    document.getElementById("lessonCounter").textContent = `${idx + 1} / ${total}`;

    // Populate grouped 30-lesson select once, then sync selected index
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
      ${lesson.formula ? `<div class="lesson-formula">核心关系：${escapeHtml(lesson.formula)}</div>` : ""}
      <div class="lesson-grid">
        <div class="lesson-box">
          <h3>【点】核心概念</h3>
          <p>${escapeHtml(lesson.point)}</p>
        </div>
        <div class="lesson-box">
          <h3>【线】市场传导链</h3>
          <p>${escapeHtml(lesson.line)}</p>
        </div>
        <div class="lesson-box is-today">
          <h3>【面】结合今日实测盘面</h3>
          <p>${escapeHtml(lesson.today_analysis)}</p>
          ${chipsHtml ? `<div class="lesson-chips">${chipsHtml}</div>` : ""}
        </div>
      </div>
      <div class="lesson-footer">
        <div class="lesson-watch"><strong>🔍 后续观察信号：</strong>${escapeHtml(lesson.watch_signal || "")}</div>
        ${newsHtml ? `<div class="lesson-news-links"><strong>📎 关联官方/权威动态：</strong>${newsHtml}</div>` : ""}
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
      root.innerHTML = `<div class="cal-note">当前筛选/搜索条件下暂无公告。</div>`;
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
              <span class="badge ${badgeCls}">${icon} ${escapeHtml(it.tier_label)}</span>
              <span class="news-agency">${escapeHtml(it.agency)}</span>
              <span class="news-time">${escapeHtml(it.published_at || "近期")}</span>
            </div>
            <a class="news-title" href="${escapeHtml(it.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(it.title)} ↗</a>
            ${tagsHtml ? `<div class="news-tags">${tagsHtml}</div>` : ""}
          </article>
        `;
      })
      .join("");

    if (filtered.length > 8) {
      moreBtn.classList.remove("hidden");
      moreBtn.textContent = state.newsExpanded ? "收起公告列表" : `展开全部 ${filtered.length} 条公告`;
    } else {
      moreBtn.classList.add("hidden");
    }
  }

  function renderCalendar(events) {
    const root = document.getElementById("calendarList");
    if (!events || !events.length) {
      root.innerHTML = `<div class="cal-note">未来 30 天暂无排期事件。</div>`;
      return;
    }
    const today = new Date();
    today.setHours(0, 0, 0, 0);

    root.innerHTML = events
      .map((ev) => {
        const d = new Date(`${ev.date}T00:00:00`);
        const diffDays = Math.round((d - today) / 86400000);
        const countdown = diffDays === 0 ? "今天" : diffDays === 1 ? "明天" : diffDays > 1 ? `D-${diffDays}` : "已过";
        const isSoon = diffDays >= 0 && diffDays <= 3;
        const flag = ev.country === "US" ? "🇺🇸 美国" : "🇨🇳 中国";
        return `
          <div class="cal-item ${isSoon ? "is-soon" : ""}">
            <div class="cal-top">
              <span class="cal-date">${escapeHtml(ev.date)} ${escapeHtml(ev.time_bjt)} BJT</span>
              <span class="cal-tag">${flag} · ${countdown}</span>
            </div>
            <div class="cal-title">${escapeHtml(ev.title)}</div>
            <div class="cal-note">${escapeHtml(ev.note)}</div>
            <div><a class="source-link" href="${escapeHtml(ev.source_url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(ev.agency)} 官方日程 ↗</a></div>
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
      badge.className = "pill pill-ok";
      badge.textContent = ageHours < 1 ? "刚刚更新" : `${ageHours.toFixed(1)} 小时前更新`;
      banner.classList.add("hidden");
    } else {
      badge.className = "pill pill-warn";
      badge.textContent = `滞后 ${Math.floor(ageHours)} 小时`;
      banner.textContent = `⚠️ 当前快照已超过 24 小时未刷新（可能因周末休市或 GitHub Actions 未运行），请勿将滞后数据当作实时行情。`;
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

    document.getElementById("searchInput")?.addEventListener("input", (e) => {
      state.query = e.target.value || "";
      renderSections();
      renderAnnouncements();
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
    toggle.textContent = saved === "dark" ? "浅色" : "深色";
    toggle.addEventListener("click", () => {
      const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem("macro-theme", next);
      toggle.textContent = next === "dark" ? "浅色" : "深色";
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
        `官方 ${tc.official || 0} · 多源 ${tc.cross_checked || 0} · 冲突 ${tc.conflict || 0} · 单源 ${tc.single_source || 0}`;

      state.lessonIdx = data.daily_lesson?.today_index ?? 0;

      updateFreshness(data.generated_at_utc);
      renderTicker();
      renderLesson();
      renderSections();
      renderAnnouncements();
      renderCalendar(data.calendar);
    } catch (err) {
      const banner = document.getElementById("alertBanner");
      banner.textContent = `读取 data/latest.json 失败：${err.message}。请先运行 python3 scripts/fetch_macro_data.py 生成数据。`;
      banner.classList.remove("hidden");
      document.getElementById("sectionsRoot").innerHTML = "";
    }
  }

  init();
})();
