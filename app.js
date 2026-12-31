(() => {
  const CORE_IDS = [
    "sh000001", "sz399006", "sh000688", "hkHSI", "usdcnh",
    "usSP500", "usIXIC", "xau", "dxy", "us10y",
  ];
  const TIER_ICONS = { official: "✅", cross_checked: "🟡", conflict: "🔴", single_source: "🟠", unavailable: "⚪" };
  const CN_BOND_FALLBACK = "https://data.eastmoney.com/cjsj/zmgz.html";

  let state = { data: null, lessonIdx: 0, newsMode: "official", newsExpanded: false };

  function esc(s) {
    return String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function fmtNum(v, dec) {
    if (v === null || v === undefined || Number.isNaN(Number(v))) return "--";
    return Number(v).toLocaleString("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec });
  }

  function fmtDelta(m) {
    if (m.pct !== null && m.pct !== undefined) {
      const cls = m.pct > 0 ? "delta-up" : m.pct < 0 ? "delta-down" : "delta-flat";
      const s = m.pct > 0 ? "+" : "";
      return `<span class="delta ${cls}">${s}${m.pct.toFixed(2)}%</span>`;
    }
    if (m.change !== null && m.change !== undefined) {
      const cls = m.change > 0 ? "delta-up" : m.change < 0 ? "delta-down" : "delta-flat";
      const s = m.change > 0 ? "+" : "";
      return `<span class="delta ${cls}">${s}${m.change}</span>`;
    }
    return `<span class="delta delta-flat">--</span>`;
  }

  function renderCoreAndAll() {
    const metrics = state.data?.metrics || [];
    const byId = Object.fromEntries(metrics.map((m) => [m.id, m]));

    // Conflict summary pill if any
    const conflicts = metrics.filter((m) => m.tier === "conflict");
    const cPill = document.getElementById("conflictNote");
    if (conflicts.length) {
      cPill.textContent = `⚠️ ${conflicts.length} 项双源偏差（展开全部核对）`;
      cPill.classList.remove("hidden");
    }

    // Core 10 cards
    document.getElementById("coreGrid").innerHTML = CORE_IDS.map((id) => {
      const m = byId[id];
      if (!m) return "";
      const src = (m.sources || [])[0];
      // For US10Y (FRED may need proxy in CN), point to China-accessible Eastmoney bond page directly
      const linkUrl = id === "us10y" ? CN_BOND_FALLBACK : src?.url;
      const linkLabel = id === "us10y" ? "美债行情" : (src?.name || "").split("（")[0].split("(")[0].trim();
      const srcHtml = linkUrl
        ? `<a class="src-link" href="${esc(linkUrl)}" target="_blank" rel="noopener noreferrer">${esc(linkLabel)} ↗</a>`
        : "<span>--</span>";
      const icon = TIER_ICONS[m.tier] || "";
      const dateShort = (m.as_of || "").slice(5, 16) || "--";
      return `
        <article class="core-card">
          <div class="core-top">
            <span class="core-name">${esc(m.name)}</span>
            <span class="tier-dot" title="${esc(m.tier_label)}">${icon}</span>
          </div>
          <div class="core-val-row">
            <div><span class="core-val">${fmtNum(m.value, m.decimals)}</span><span class="core-unit">${esc(m.unit === "点" || m.unit === "美元/盎司" ? "" : m.unit)}</span></div>
            ${fmtDelta(m)}
          </div>
          <div class="core-foot">
            <span class="mono">${esc(dateShort)}</span>
            ${srcHtml}
          </div>
        </article>
      `;
    }).join("");

    // Collapsible full 27-metric table
    document.getElementById("allCount").textContent = `共 ${metrics.length} 项`;
    document.getElementById("allTableWrap").innerHTML = `
      <table class="compact-table">
        <thead>
          <tr><th>指标</th><th style="text-align:right">最新值</th><th>变动</th><th>验证</th><th>口径</th><th>来源入口</th></tr>
        </thead>
        <tbody>
          ${metrics
            .map((m) => {
              const icon = TIER_ICONS[m.tier] || "";
              const links = (m.sources || [])
                .map((s) => `<a class="src-link" href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.name.split("（")[0])} ↗</a>`)
                .join(" · ");
              return `
                <tr>
                  <td>${esc(m.name)}</td>
                  <td class="num">${fmtNum(m.value, m.decimals)} <span class="core-unit">${esc(m.unit)}</span></td>
                  <td>${fmtDelta(m)}</td>
                  <td title="${esc(m.cross_check?.detail || m.tier_label)}">${icon} ${esc(m.tier_label)}</td>
                  <td class="mono dim">${esc(m.as_of || "--")}</td>
                  <td>${links || "--"}</td>
                </tr>
              `;
            })
            .join("")}
        </tbody>
      </table>
    `;
  }

  function renderNationalTeamETFs() {
    const etf = state.data?.national_team_etfs;
    const panel = document.getElementById("etfPanel");
    if (!etf || !etf.items?.length) {
      panel?.classList.add("hidden");
      return;
    }
    document.getElementById("etfSummary").textContent =
      `合计成交 ${etf.total_amount_yi.toFixed(2)} 亿元 · ${etf.up_count}/${etf.total_count} 上涨`;

    document.getElementById("etfGrid").innerHTML = etf.items
      .map((item) => {
        const pct = item.pct;
        const cls = pct > 0 ? "delta-up" : pct < 0 ? "delta-down" : "delta-flat";
        const sign = pct > 0 ? "+" : "";
        return `
          <a class="etf-cell" href="${esc(item.url)}" target="_blank" rel="noopener noreferrer" title="点击查看 ${esc(item.name)} 行情">
            <div class="etf-left">
              <span class="etf-name">${esc(item.name)}</span>
              <span class="etf-code">${esc(item.code)} · ${fmtNum(item.price, 3)}</span>
            </div>
            <div class="etf-right">
              <span class="etf-amt">${item.amount_yi.toFixed(2)} 亿</span>
              <span class="delta ${cls}">${pct != null ? `${sign}${pct.toFixed(2)}%` : "--"}</span>
            </div>
          </a>
        `;
      })
      .join("");
  }

  function renderLesson() {
    const dl = state.data?.daily_lesson;
    if (!dl || !dl.catalog?.length) return;
    const total = dl.catalog.length;
    const idx = ((state.lessonIdx % total) + total) % total;
    const L = dl.catalog[idx];

    document.getElementById("lessonCategory").textContent = `${L.category} · ${idx + 1}/${total}`;

    const sel = document.getElementById("lessonSelect");
    if (sel.options.length !== total) {
      const groups = new Map();
      dl.catalog.forEach((item, i) => {
        const c = item.category || "综合";
        if (!groups.has(c)) groups.set(c, []);
        groups.get(c).push({ item, i });
      });
      sel.innerHTML = Array.from(groups.entries())
        .map(([c, list]) => {
          const opts = list
            .map(({ item, i }) => {
              const mark = i === dl.today_index ? "★ " : "";
              return `<option value="${i}">${String(i + 1).padStart(2, "0")}. ${mark}${esc(item.title.split("：")[0])}</option>`;
            })
            .join("");
          return `<optgroup label="${esc(c)}">${opts}</optgroup>`;
        })
        .join("");
    }
    sel.value = String(idx);

    const firstNews = (L.related_news || [])[0];
    const newsHtml = firstNews
      ? `<div>📎 关联动态：<a class="src-link" href="${esc(firstNews.url)}" target="_blank" rel="noopener noreferrer">[${esc(firstNews.agency)}] ${esc(firstNews.title)} ↗</a></div>`
      : "";

    const hasCapital = Boolean(L.capital_source || L.operator || L.playbook);
    const capitalRows = [
      L.capital_source ? `<div class="cap-row"><span class="cap-label">资金来源</span><span class="cap-val">${esc(L.capital_source)}</span></div>` : "",
      L.operator ? `<div class="cap-row"><span class="cap-label">操作主体</span><span class="cap-val">${esc(L.operator)}</span></div>` : "",
      L.playbook ? `<div class="cap-row"><span class="cap-label">操作方式</span><span class="cap-val">${esc(L.playbook)}</span></div>` : "",
    ].join("");
    const capitalHtml = hasCapital
      ? `<div class="capital-map" aria-label="市场资金与操作图谱">${capitalRows}</div>`
      : "";

    const isPlayerLesson = L.category === "全球资金与操作主体";
    const moreLabel = isPlayerLesson || !hasCapital
      ? "展开公式、传导链与观察信号"
      : "展开资金图谱、公式与传导链";

    document.getElementById("lessonBody").innerHTML = `
      <h3 class="lesson-title">${esc(L.title)}</h3>
      <p class="lesson-summary">${esc(L.point)}</p>
      <p class="lesson-today"><strong>今日盘面：</strong>${esc(L.today_analysis)}</p>
      ${isPlayerLesson ? capitalHtml : ""}
      <details class="lesson-more">
        <summary>${moreLabel}</summary>
        <div class="lesson-more-body">
          ${!isPlayerLesson ? capitalHtml : ""}
          ${L.formula ? `<div class="lesson-formula">公式：${esc(L.formula)}</div>` : ""}
          <div><strong>传导链：</strong>${esc(L.line)}</div>
          <div><strong>观察信号：</strong>${esc(L.watch_signal)}</div>
          ${newsHtml}
        </div>
      </details>
    `;
  }

  function renderNews() {
    const items = (state.data?.announcements || []).filter((it) =>
      state.newsMode === "official" ? it.tier === "official" : true
    );
    const limit = state.newsExpanded ? 15 : 5;
    const visible = items.slice(0, limit);

    document.getElementById("newsList").innerHTML = visible.length
      ? visible
          .map(
            (it) => `
          <div class="wire-row">
            <a class="wire-title" href="${esc(it.url)}" target="_blank" rel="noopener noreferrer">${esc(it.title)} ↗</a>
            <div class="wire-meta">
              <span>${it.tier === "official" ? "✅" : "🟡"} ${esc(it.agency)}</span>
              <span>${esc(it.published_at || "近期")}</span>
            </div>
          </div>
        `
          )
          .join("")
      : `<div class="dim">暂无公告</div>`;

    const btn = document.getElementById("newsToggle");
    if (items.length > 5) {
      btn.classList.remove("hidden");
      btn.textContent = state.newsExpanded ? "收起" : `展开更多（共 ${Math.min(items.length, 15)} 条）`;
    } else {
      btn.classList.add("hidden");
    }
  }

  function renderCalendar() {
    const events = (state.data?.calendar || []).slice(0, 4);
    const today = new Date();
    today.setHours(0, 0, 0, 0);

    document.getElementById("calendarList").innerHTML = events.length
      ? events
          .map((ev) => {
            const d = new Date(`${ev.date}T00:00:00`);
            const diff = Math.round((d - today) / 86400000);
            const cd = diff === 0 ? "今天" : diff === 1 ? "明天" : diff > 1 ? `D-${diff}` : "已过";
            return `
              <div class="cal-row">
                <div class="cal-top">
                  <span class="cal-date">${esc(ev.date)} ${esc(ev.time_bjt)}</span>
                  <span class="cal-cd">${esc(ev.country)} · ${cd}</span>
                </div>
                <a class="cal-name" href="${esc(ev.source_url)}" target="_blank" rel="noopener noreferrer">${esc(ev.title)} ↗</a>
              </div>
            `;
          })
          .join("")
      : `<div class="dim">近期无重要排期</div>`;
  }

  function bindEvents() {
    document.getElementById("lessonSelect")?.addEventListener("change", (e) => {
      state.lessonIdx = Number(e.target.value);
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

    document.querySelectorAll(".mini-tab[data-news]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".mini-tab[data-news]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.newsMode = btn.dataset.news;
        state.newsExpanded = false;
        renderNews();
      });
    });

    document.getElementById("newsToggle")?.addEventListener("click", () => {
      state.newsExpanded = !state.newsExpanded;
      renderNews();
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
    bindEvents();
    try {
      const resp = await fetch(`./data/latest.json?t=${Date.now()}`);
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      state.data = await resp.json();

      document.getElementById("generatedAt").textContent = (state.data.generated_at_bjt || "").replace(" GMT+8", "");
      const ageH = (Date.now() - new Date(state.data.generated_at_utc).getTime()) / 3600000;
      const dot = document.getElementById("freshnessBadge");
      if (ageH <= 24) {
        dot.textContent = "● 正常";
      } else {
        dot.textContent = `● 滞后${Math.floor(ageH)}h`;
        dot.classList.add("warn");
        const b = document.getElementById("alertBanner");
        b.textContent = `当前快照已超过 24 小时未刷新（周末休市或定时任务延迟）。`;
        b.classList.remove("hidden");
      }

      state.lessonIdx = state.data.daily_lesson?.today_index ?? 0;
      renderLesson();
      renderCoreAndAll();
      renderNationalTeamETFs();
      renderNews();
      renderCalendar();
    } catch (err) {
      const b = document.getElementById("alertBanner");
      b.textContent = `加载数据失败：${err.message}`;
      b.classList.remove("hidden");
    }
  }

  init();
})();
