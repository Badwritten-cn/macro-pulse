(() => {
  const CORE_IDS = [
    "sh000001", "sz399001", "sz399006", "sh000688",
    "hkHSI", "hkHSTECH", "usSP500", "usIXIC",
    "usdcnh", "dxy", "xau", "us10y",
  ];

  const CORE_SHORT_NAMES = {
    usdcnh: "离岸人民币 CNH",
    us10y: "美国 10Y 国债",
    xau: "伦敦现货金 XAU",
  };

  const TIER_META = {
    official: { cls: "tier-official", short: "官方" },
    cross_checked: { cls: "tier-cross", short: "双源" },
    media: { cls: "tier-cross", short: "媒体" },
    single_source: { cls: "tier-single", short: "单源" },
    conflict: { cls: "tier-conflict", short: "偏差" },
    unavailable: { cls: "tier-unavailable", short: "暂缺" },
  };

  const METRIC_CATS = [
    { key: "all", label: "全部" },
    { key: "equities", label: "股指" },
    { key: "fx", label: "汇率" },
    { key: "commodities", label: "商品" },
    { key: "rates", label: "利率" },
    { key: "cn_macro", label: "中国宏观" },
  ];

  const CN_BOND_FALLBACK = "https://data.eastmoney.com/cjsj/zmgz.html";

  let state = {
    data: null,
    lessonIdx: 0,
    newsMode: "official",
    newsExpanded: false,
    metricCat: "all",
    metricQuery: "",
  };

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

  function fmtYtd(m) {
    const baseTip = m.ytd_base_date
      ? `${m.ytd_year || ""} 年内变动（基准 ${m.ytd_base_date} 收盘 ${m.ytd_base_value}）`
      : "年初至今变动";
    if (m.ytd_pct !== null && m.ytd_pct !== undefined) {
      const cls = m.ytd_pct > 0 ? "up" : m.ytd_pct < 0 ? "down" : "flat";
      const s = m.ytd_pct > 0 ? "+" : "";
      return `<span class="ytd-val ${cls}" title="${esc(baseTip)}">${s}${Number(m.ytd_pct).toFixed(2)}%</span>`;
    }
    if (m.ytd_bp !== null && m.ytd_bp !== undefined) {
      const cls = m.ytd_bp > 0 ? "up" : m.ytd_bp < 0 ? "down" : "flat";
      const s = m.ytd_bp > 0 ? "+" : "";
      return `<span class="ytd-val ${cls}" title="${esc(baseTip)}">${s}${m.ytd_bp}bp</span>`;
    }
    return `<span class="dim">--</span>`;
  }

  function renderTierBadge(tier, titleText) {
    const meta = TIER_META[tier] || TIER_META.unavailable;
    return `<span class="tier-badge ${meta.cls}" title="${esc(titleText || meta.short)}"><i class="t-dot"></i>${meta.short}</span>`;
  }

  function renderSparkline(values, m, small = false) {
    if (!Array.isArray(values) || values.length < 2) {
      return small ? `<span class="dim">--</span>` : "";
    }
    const nums = values.map(Number).filter((n) => !Number.isNaN(n));
    if (nums.length < 2) return small ? `<span class="dim">--</span>` : "";

    const w = 78;
    const h = 22;
    const padX = 2;
    const padY = 3;
    const min = Math.min(...nums);
    const max = Math.max(...nums);
    const span = max - min || 1;

    const pts = nums.map((v, i) => {
      const x = padX + (i / (nums.length - 1)) * (w - padX * 2);
      const y = h - padY - ((v - min) / span) * (h - padY * 2);
      return [Number(x.toFixed(1)), Number(y.toFixed(1))];
    });

    const lineD = pts.map(([x, y], i) => `${i === 0 ? "M" : "L"}${x},${y}`).join(" ");
    const areaD = `${lineD} L${pts[pts.length - 1][0]},${h} L${pts[0][0]},${h} Z`;
    const trend = nums[nums.length - 1] - nums[0];
    const color = trend > 0 ? "var(--up)" : trend < 0 ? "var(--down)" : "var(--text-muted)";
    const [lx, ly] = pts[pts.length - 1];

    return `
      <svg class="spark-svg${small ? " sm" : ""}" viewBox="0 0 ${w} ${h}" aria-hidden="true">
        <path d="${areaD}" fill="${color}" fill-opacity="0.12" />
        <path d="${lineD}" fill="none" stroke="${color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
        <circle cx="${lx}" cy="${ly}" r="2" fill="${color}" />
      </svg>
    `;
  }

  function renderCore() {
    const metrics = state.data?.metrics || [];
    const byId = Object.fromEntries(metrics.map((m) => [m.id, m]));

    const conflicts = metrics.filter((m) => m.tier === "conflict");
    const cPill = document.getElementById("conflictNote");
    if (conflicts.length) {
      cPill.textContent = `⚠ ${conflicts.length} 项双源偏差（展开核对）`;
      cPill.classList.remove("hidden");
    } else {
      cPill.classList.add("hidden");
    }

    document.getElementById("coreGrid").innerHTML = CORE_IDS.map((id) => {
      const m = byId[id];
      if (!m) return "";
      const src = (m.sources || [])[0];
      const linkUrl = id === "us10y" ? CN_BOND_FALLBACK : src?.url;
      const linkLabel = id === "us10y" ? "美债行情" : (src?.name || "").split("（")[0].split("(")[0].trim();
      const srcHtml = linkUrl
        ? `<a class="src-link" href="${esc(linkUrl)}" target="_blank" rel="noopener noreferrer">${esc(linkLabel)} ↗</a>`
        : "<span>--</span>";
      const dateShort = (m.as_of || "").slice(5, 16) || "--";
      const unitShort = m.unit === "点" || m.unit === "美元/盎司" ? "" : m.unit;
      const hasYtd = m.ytd_pct != null || m.ytd_bp != null;
      const ytdHtml = hasYtd
        ? `<span class="core-ytd"><span class="core-ytd-lbl">年内</span>${fmtYtd(m)}</span>`
        : `<span class="core-ytd"><span class="core-ytd-lbl">近${m.sparkline?.length || 0}期</span></span>`;
      const sparkSvg = m.sparkline?.length >= 2 ? renderSparkline(m.sparkline, m, false) : "";
      const sparkHtml = hasYtd || sparkSvg
        ? `<div class="core-spark-row">${ytdHtml}${sparkSvg}</div>`
        : "";

      const displayName = CORE_SHORT_NAMES[id] || m.name;
      return `
        <article class="core-card" data-metric-id="${esc(m.id)}">
          <div class="core-top">
            <span class="core-name" title="${esc(m.name)}">${esc(displayName)}</span>
            ${renderTierBadge(m.tier, m.cross_check?.detail || m.tier_label)}
          </div>
          <div class="core-val-row">
            <div class="core-val-wrap"><span class="core-val">${fmtNum(m.value, m.decimals)}</span><span class="core-unit">${esc(unitShort)}</span></div>
            ${fmtDelta(m)}
          </div>
          ${sparkHtml}
          <div class="core-foot">
            <span class="mono">${esc(dateShort)}</span>
            ${srcHtml}
          </div>
        </article>
      `;
    }).join("");

    document.getElementById("allCount").textContent = `共 ${metrics.length} 项`;
  }

  function renderAllMetricsTable() {
    const metrics = state.data?.metrics || [];
    const tabsEl = document.getElementById("metricCatTabs");

    if (tabsEl) {
      tabsEl.innerHTML = METRIC_CATS.map((c) => {
        const cnt = c.key === "all" ? metrics.length : metrics.filter((m) => m.category === c.key).length;
        const active = state.metricCat === c.key ? " active" : "";
        return `<button class="mini-tab${active}" data-mcat="${c.key}" type="button" role="tab" aria-selected="${state.metricCat === c.key}">${esc(c.label)} ${cnt}</button>`;
      }).join("");
    }

    const q = state.metricQuery.trim().toLowerCase();
    const filtered = metrics.filter((m) => {
      if (state.metricCat !== "all" && m.category !== state.metricCat) return false;
      if (!q) return true;
      return (
        (m.name || "").toLowerCase().includes(q) ||
        (m.id || "").toLowerCase().includes(q) ||
        (m.note || "").toLowerCase().includes(q)
      );
    });

    const wrap = document.getElementById("allTableWrap");
    if (!filtered.length) {
      wrap.innerHTML = `<div class="table-empty">未匹配到符合 “${esc(state.metricQuery)}” 的指标</div>`;
      return;
    }

    wrap.innerHTML = `
      <table class="compact-table">
        <thead>
          <tr>
            <th>指标</th>
            <th style="text-align:right">最新值</th>
            <th>日变动</th>
            <th>年内 YTD</th>
            <th>近20期走势</th>
            <th>验证</th>
            <th>口径</th>
            <th>来源入口</th>
          </tr>
        </thead>
        <tbody>
          ${filtered
            .map((m) => {
              const links = (m.sources || [])
                .map((s) => `<a class="src-link" href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.name.split("（")[0])} ↗</a>`)
                .join(" · ");
              return `
                <tr>
                  <td title="${esc(m.note || m.name)}">${esc(m.name)}</td>
                  <td class="num">${fmtNum(m.value, m.decimals)} <span class="core-unit">${esc(m.unit)}</span></td>
                  <td>${fmtDelta(m)}</td>
                  <td>${fmtYtd(m)}</td>
                  <td>${renderSparkline(m.sparkline, m, true)}</td>
                  <td>${renderTierBadge(m.tier, m.cross_check?.detail || m.tier_label)}</td>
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
    const totalYi = Number(etf.total_amount_yi || 0);
    document.getElementById("etfSummary").textContent =
      `合计成交 ${totalYi.toFixed(2)} 亿元 · ${etf.up_count}/${etf.total_count} 上涨`;

    document.getElementById("etfGrid").innerHTML = etf.items
      .map((item) => {
        const pct = item.pct;
        const cls = pct > 0 ? "delta-up" : pct < 0 ? "delta-down" : "delta-flat";
        const sign = pct > 0 ? "+" : "";
        const sharePct = totalYi > 0 ? (Number(item.amount_yi || 0) / totalYi) * 100 : 0;
        const barW = Math.min(100, Math.max(2, sharePct)).toFixed(1);
        const etfYtdCls = item.ytd_pct > 0 ? "up" : item.ytd_pct < 0 ? "down" : "flat";
        const etfYtdSign = item.ytd_pct > 0 ? "+" : "";
        const etfYtdTip = item.ytd_base_date ? `前复权基准 ${item.ytd_base_date} 收盘 ${item.ytd_base_value}` : "";
        const etfYtdHtml = item.ytd_pct != null
          ? `<span class="etf-ytd ${etfYtdCls}" title="${esc(etfYtdTip)}">年内 ${etfYtdSign}${Number(item.ytd_pct).toFixed(1)}%</span>`
          : "";
        return `
          <a class="etf-cell" href="${esc(item.url)}" target="_blank" rel="noopener noreferrer" title="点击查看 ${esc(item.name)} 行情（占 6 只合计成交 ${sharePct.toFixed(1)}%）">
            <div class="etf-main">
              <div class="etf-left">
                <span class="etf-name">${esc(item.name)}</span>
                <span class="etf-code">${esc(item.code)} · ${fmtNum(item.price, 3)}</span>
              </div>
              <div class="etf-right">
                <span class="etf-amt">${Number(item.amount_yi).toFixed(2)} 亿</span>
                <span class="delta ${cls}">${pct != null ? `${sign}${pct.toFixed(2)}%` : "--"}</span>
              </div>
            </div>
            <div class="etf-share-row">
              ${etfYtdHtml}
              <div class="etf-bar-track"><div class="etf-bar-fill" style="width:${barW}%"></div></div>
              <span class="etf-share-pct">${sharePct.toFixed(1)}%</span>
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
    state.lessonIdx = idx;
    const L = dl.catalog[idx];

    document.getElementById("lessonCategory").textContent = `${L.category} · ${idx + 1}/${total}`;

    // Show "★ 今日" button when browsing other lessons
    const todayBtn = document.getElementById("lessonTodayBtn");
    if (todayBtn) {
      if (idx !== dl.today_index) todayBtn.classList.remove("hidden");
      else todayBtn.classList.add("hidden");
    }

    // Build category groups once
    const groups = new Map();
    dl.catalog.forEach((item, i) => {
      const c = item.category || "综合";
      if (!groups.has(c)) groups.set(c, []);
      groups.get(c).push({ item, i });
    });

    const sel = document.getElementById("lessonSelect");
    if (sel.options.length !== total) {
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

    // Render 6 Category Quick-Jump Pills
    const catBar = document.getElementById("lessonCatBar");
    if (catBar) {
      catBar.innerHTML = Array.from(groups.entries())
        .map(([c, list]) => {
          const active = c === L.category ? " active" : "";
          const firstIdx = list[0].i;
          return `<button class="cat-pill${active}" type="button" role="tab" aria-selected="${c === L.category}" data-cat-idx="${firstIdx}">${esc(c)}<span class="cat-cnt">${list.length}</span></button>`;
        })
        .join("");
    }

    // Live Related Metrics Chips
    const byId = Object.fromEntries((state.data?.metrics || []).map((m) => [m.id, m]));
    const relatedChips = (L.related_metrics || [])
      .map((mid) => byId[mid])
      .filter(Boolean)
      .map((m) => {
        const unitShort = m.unit === "点" || m.unit === "美元/盎司" ? "" : m.unit;
        let deltaHtml = "";
        if (m.pct != null) {
          const dc = m.pct > 0 ? "up" : m.pct < 0 ? "down" : "flat";
          const s = m.pct > 0 ? "+" : "";
          deltaHtml = `<span class="metric-chip-delta ${dc}">${s}${m.pct.toFixed(2)}%</span>`;
        } else if (m.change != null) {
          const dc = m.change > 0 ? "up" : m.change < 0 ? "down" : "flat";
          const s = m.change > 0 ? "+" : "";
          deltaHtml = `<span class="metric-chip-delta ${dc}">${s}${m.change}</span>`;
        }
        return `
          <a class="metric-chip" href="#corePanel" data-jump-metric="${esc(m.id)}" title="定位关联指标：${esc(m.name)}">
            <span class="metric-chip-name">${esc(m.name)}</span>
            <span class="metric-chip-val">${fmtNum(m.value, m.decimals)}${esc(unitShort)}</span>
            ${deltaHtml}
          </a>
        `;
      })
      .join("");
    const chipsHtml = relatedChips ? `<div class="lesson-metrics-strip" aria-label="本课关联实时指标">${relatedChips}</div>` : "";

    const firstNews = (L.related_news || [])[0];
    const newsHtml = firstNews
      ? `<div>📎 关联动态：<a class="src-link" href="${esc(firstNews.url)}" target="_blank" rel="noopener noreferrer">[${esc(firstNews.agency)}] ${esc(firstNews.title)} ↗</a></div>`
      : "";

    const hasCapital = Boolean(L.capital_source || L.operator || L.playbook);
    const capitalCols = [
      L.capital_source ? `<div class="cap-col"><div class="cap-head"><span class="cap-label">资金来源</span><span class="cap-step">01</span></div><div class="cap-val">${esc(L.capital_source)}</div></div>` : "",
      L.operator ? `<div class="cap-col"><div class="cap-head"><span class="cap-label">操作主体</span><span class="cap-step">02</span></div><div class="cap-val">${esc(L.operator)}</div></div>` : "",
      L.playbook ? `<div class="cap-col"><div class="cap-head"><span class="cap-label">操作方式</span><span class="cap-step">03</span></div><div class="cap-val">${esc(L.playbook)}</div></div>` : "",
    ].join("");
    const capitalHtml = hasCapital
      ? `<div class="capital-map" aria-label="市场资金与操作图谱">${capitalCols}</div>`
      : "";

    const isPlayerLesson = L.category === "全球资金与操作主体";
    const moreLabel = isPlayerLesson || !hasCapital
      ? "展开公式、传导链与观察信号"
      : "展开资金图谱、公式与传导链";

    document.getElementById("lessonBody").innerHTML = `
      <h3 class="lesson-title">${esc(L.title)}</h3>
      <p class="lesson-summary">${esc(L.point)}</p>
      <p class="lesson-today"><strong>今日盘面：</strong>${esc(L.today_analysis)}</p>
      ${chipsHtml}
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
              ${renderTierBadge(it.tier === "official" ? "official" : "media", it.tier_label)}
              <span>${esc(it.agency)}</span>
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
    const events = (state.data?.calendar || []).slice(0, 5);
    const today = new Date();
    today.setHours(0, 0, 0, 0);

    document.getElementById("calendarList").innerHTML = events.length
      ? events
          .map((ev) => {
            const d = new Date(`${ev.date}T00:00:00`);
            const diff = Math.round((d - today) / 86400000);
            const cd = diff === 0 ? "今天" : diff === 1 ? "明天" : diff > 1 ? `D-${diff}` : "已过";
            const cdCls = diff === 0 ? " today" : diff === 1 ? " soon" : "";
            return `
              <div class="cal-row">
                <div class="cal-top">
                  <span class="cal-date">${esc(ev.date)} ${esc(ev.time_bjt)}</span>
                  <span class="cal-cd${cdCls}">${esc(ev.country)} · ${cd}</span>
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
    document.getElementById("lessonTodayBtn")?.addEventListener("click", () => {
      state.lessonIdx = state.data?.daily_lesson?.today_index ?? 0;
      renderLesson();
    });

    // Category quick pills
    document.getElementById("lessonCatBar")?.addEventListener("click", (e) => {
      const btn = e.target.closest(".cat-pill[data-cat-idx]");
      if (!btn) return;
      state.lessonIdx = Number(btn.dataset.catIdx);
      renderLesson();
    });

    // Related metric chip click: if not in CORE_IDS, auto-open full table and filter
    document.getElementById("lessonBody")?.addEventListener("click", (e) => {
      const chip = e.target.closest(".metric-chip[data-jump-metric]");
      if (!chip) return;
      const mid = chip.dataset.jumpMetric;
      if (!CORE_IDS.includes(mid)) {
        const det = document.getElementById("allMetricsDetails");
        if (det) det.open = true;
        const m = (state.data?.metrics || []).find((x) => x.id === mid);
        if (m) {
          state.metricCat = m.category || "all";
          state.metricQuery = "";
          const input = document.getElementById("metricSearch");
          if (input) input.value = "";
          renderAllMetricsTable();
        }
      }
    });

    // Keyboard ← / → shortcuts for flipping lessons
    document.addEventListener("keydown", (e) => {
      const tag = (document.activeElement?.tagName || "").toLowerCase();
      if (tag === "input" || tag === "textarea" || tag === "select") return;
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      if (e.key === "ArrowLeft") {
        state.lessonIdx -= 1;
        renderLesson();
      } else if (e.key === "ArrowRight") {
        state.lessonIdx += 1;
        renderLesson();
      }
    });

    // All-29 table category tabs & search
    document.getElementById("metricCatTabs")?.addEventListener("click", (e) => {
      const btn = e.target.closest(".mini-tab[data-mcat]");
      if (!btn) return;
      state.metricCat = btn.dataset.mcat;
      renderAllMetricsTable();
    });

    document.getElementById("metricSearch")?.addEventListener("input", (e) => {
      state.metricQuery = e.target.value || "";
      renderAllMetricsTable();
    });

    // News filter tabs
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

    // Topbar section active state highlight on click
    document.querySelectorAll(".top-nav-link").forEach((link) => {
      link.addEventListener("click", () => {
        document.querySelectorAll(".top-nav-link").forEach((a) => a.classList.remove("active"));
        link.classList.add("active");
      });
    });

    // Theme toggle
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
      renderCore();
      renderAllMetricsTable();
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
