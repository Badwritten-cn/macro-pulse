(() => {
  const CATEGORY_META = [
    { id: "equities", title: "全球股指与波动率" },
    { id: "commodities", title: "黄金、大宗商品与加密" },
    { id: "fx", title: "汇率与美元" },
    { id: "rates", title: "美债收益率与中资利率" },
    { id: "cn_macro", title: "国内宏观经济指标" },
  ];

  const TIER_ICONS = {
    official: "✅",
    cross_checked: "🟡",
    conflict: "🔴",
    single_source: "🟠",
    unavailable: "⚪",
  };

  let state = { data: null, tier: "all" };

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

  function formatDelta(m) {
    if (m.pct !== null && m.pct !== undefined) {
      const sign = m.pct > 0 ? "+" : "";
      const cls = m.pct > 0 ? "delta-up" : m.pct < 0 ? "delta-down" : "delta-flat";
      return `<span class="delta ${cls}">${sign}${m.pct.toFixed(2)}%</span>`;
    }
    if (m.change !== null && m.change !== undefined) {
      const sign = m.change > 0 ? "+" : "";
      const cls = m.change > 0 ? "delta-up" : m.change < 0 ? "delta-down" : "delta-flat";
      return `<span class="delta ${cls}">${sign}${m.change}</span>`;
    }
    return `<span class="delta delta-flat">--</span>`;
  }

  function renderSparkline(points, isUp) {
    if (!Array.isArray(points) || points.length < 2) return "";
    const min = Math.min(...points);
    const max = Math.max(...points);
    const span = max - min || 1;
    const w = 220;
    const h = 26;
    const coords = points.map((v, i) => {
      const x = (i / (points.length - 1)) * w;
      const y = h - ((v - min) / span) * (h - 4) - 2;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    });
    const stroke = isUp === true ? "var(--up)" : isUp === false ? "var(--down)" : "var(--accent)";
    return `
      <div class="sparkline-wrap" title="近期走势（${points.length} 个观测点）">
        <svg viewBox="0 0 ${w} ${h}" width="100%" height="${h}" preserveAspectRatio="none">
          <polyline fill="none" stroke="${stroke}" stroke-width="1.8" points="${coords.join(" ")}" />
        </svg>
      </div>
    `;
  }

  function renderCard(m) {
    const icon = TIER_ICONS[m.tier] || "";
    const isUp = m.pct != null ? m.pct > 0 : m.change != null ? m.change > 0 : null;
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
      <article class="card ${m.tier === "conflict" ? "is-conflict" : ""}" data-tier="${escapeHtml(m.tier)}">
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
        ${renderSparkline(m.sparkline, isUp)}
        ${conflictHtml}
        <div class="card-meta">
          <div class="card-meta-row">
            <span>数据口径</span>
            <span>${escapeHtml(m.as_of || "暂缺")}</span>
          </div>
          ${m.note ? `<div class="card-meta-row"><span>说明</span><span>${escapeHtml(m.note)}</span></div>` : ""}
          <div class="source-links">${sourcesHtml || "<span>暂无可用数据源</span>"}</div>
        </div>
      </article>
    `;
  }

  function renderSections() {
    const root = document.getElementById("sectionsRoot");
    const metrics = state.data?.metrics || [];
    const filtered = state.tier === "all" ? metrics : metrics.filter((m) => m.tier === state.tier);

    if (!filtered.length) {
      root.innerHTML = `<div class="loading-state">当前筛选条件下暂无指标。</div>`;
      return;
    }

    const html = CATEGORY_META.map((cat) => {
      const items = filtered.filter((m) => m.category === cat.id);
      if (!items.length) return "";
      return `
        <section class="category-block">
          <h2>${escapeHtml(cat.title)} <span class="category-count">(${items.length})</span></h2>
          <div class="cards-grid">
            ${items.map(renderCard).join("")}
          </div>
        </section>
      `;
    }).join("");

    root.innerHTML = html;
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
        const countdown = diffDays === 0 ? "今天" : diffDays > 0 ? `D-${diffDays}` : "已过";
        const flag = ev.country === "US" ? "🇺🇸 美国" : "🇨🇳 中国";
        return `
          <div class="cal-item">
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
      badge.textContent = `数据已滞后 ${Math.floor(ageHours)} 小时`;
      banner.textContent = `⚠️ 当前快照已超过 24 小时未刷新（可能因周末休市或 GitHub Actions 未运行），请勿将滞后数据当作实时行情。`;
      banner.classList.remove("hidden");
    }
  }

  function bindControls() {
    document.querySelectorAll(".filter-chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".filter-chip").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.tier = btn.dataset.tier;
        renderSections();
      });
    });

    const toggle = document.getElementById("themeToggle");
    const saved = localStorage.getItem("macro-theme") || "dark";
    document.documentElement.setAttribute("data-theme", saved);
    toggle.textContent = saved === "dark" ? "浅色模式" : "深色模式";
    toggle.addEventListener("click", () => {
      const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem("macro-theme", next);
      toggle.textContent = next === "dark" ? "浅色模式" : "深色模式";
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
        `共 ${data.audit?.total_metrics || 0} 项 · 官方 ${tc.official || 0} / 多源一致 ${tc.cross_checked || 0} / 冲突 ${tc.conflict || 0} / 单源 ${tc.single_source || 0}`;

      updateFreshness(data.generated_at_utc);
      renderSections();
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
