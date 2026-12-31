#!/usr/bin/env python3
"""
Daily Monetary & Financial Economics Lesson Generator (40-Lesson Curriculum).
100% grounded in today's verified hard metrics, National Team ETFs, and official announcements — zero hallucinated numbers.
Each lesson includes structured market-microstructure fields:
  - capital_source: Where the money comes from (liability / funding base)
  - operator: Who makes decisions and executes orders
  - playbook: Instruments, execution path, and constraints / triggers
"""

from __future__ import annotations

import datetime as dt
from typing import Any


def _m(metrics_map: dict[str, dict[str, Any]], mid: str) -> dict[str, Any]:
    return metrics_map.get(mid) or {}


def _fmt(m: dict[str, Any], suffix: str = "") -> str:
    val = m.get("value")
    if val is None:
        return "暂缺"
    dec = m.get("decimals", 2)
    return f"{float(val):,.{dec}f}{suffix}"


def _fmt_pct(pct: Any) -> str:
    if pct is None:
        return "--"
    val = float(pct)
    sign = "+" if val > 0 else ""
    return f"{sign}{val:.2f}%"


def _etf_brief(national_team_etfs: dict[str, Any] | None) -> str:
    if not national_team_etfs or not national_team_etfs.get("items"):
        return "国家队核心宽基 ETF 实时成交数据暂缺"
    items = national_team_etfs["items"]
    total_yi = float(national_team_etfs.get("total_amount_yi") or 0.0)
    up_cnt = int(national_team_etfs.get("up_count") or 0)
    total_cnt = int(national_team_etfs.get("total_count") or len(items))
    top = max(items, key=lambda x: float(x.get("amount_yi") or 0.0))
    top_name = top.get("name", "")
    top_code = top.get("code", "")
    top_yi = float(top.get("amount_yi") or 0.0)
    top_pct = _fmt_pct(top.get("pct"))
    as_of = national_team_etfs.get("as_of") or top.get("as_of") or "--"
    return (
        f"6 只核心宽基 ETF 合计成交 {total_yi:.2f} 亿元（{up_cnt}/{total_cnt} 上涨，口径 {as_of}），"
        f"其中成交最活跃为 {top_name}({top_code}) {top_yi:.2f} 亿元（{top_pct}）"
    )


def _pick_news(announcements: list[dict[str, Any]], keywords: list[str], limit: int = 2) -> list[dict[str, Any]]:
    matched = []
    for a in announcements:
        hay = (a.get("title", "") + " " + a.get("agency", "") + " " + " ".join(a.get("tags", []))).lower()
        if any(k.lower() in hay for k in keywords):
            matched.append({
                "title": a["title"],
                "agency": a["agency"],
                "published_at": a.get("published_at", ""),
                "url": a["url"],
                "tier_label": a.get("tier_label", ""),
            })
        if len(matched) >= limit:
            break
    if not matched and announcements:
        for a in announcements:
            if a.get("tier") == "official":
                matched.append({
                    "title": a["title"],
                    "agency": a["agency"],
                    "published_at": a.get("published_at", ""),
                    "url": a["url"],
                    "tier_label": a.get("tier_label", ""),
                })
            if len(matched) >= limit:
                break
    return matched


def build_lessons(
    metrics: list[dict[str, Any]],
    announcements: list[dict[str, Any]],
    today: dt.date,
    national_team_etfs: dict[str, Any] | None = None,
) -> dict[str, Any]:
    mm = {m["id"]: m for m in metrics}

    us10y = _m(mm, "us10y")
    us2y = _m(mm, "us2y")
    tips10y = _m(mm, "tips10y")
    t10y2y = _m(mm, "t10y2y")
    t10yie = _m(mm, "t10yie")
    xau = _m(mm, "xau")
    gc = _m(mm, "gc")
    dxy = _m(mm, "dxy")
    usdcnh = _m(mm, "usdcnh")
    vix = _m(mm, "vix")
    wti = _m(mm, "wti")
    brent = _m(mm, "brent")
    copper = _m(mm, "copper")
    btc = _m(mm, "btc")
    lpr1 = _m(mm, "cn_lpr_lpr1y")
    lpr5 = _m(mm, "cn_lpr_lpr5y")
    cpi = _m(mm, "cn_cpi_national_same")
    pmi = _m(mm, "cn_pmi_make_index")
    npmi = _m(mm, "cn_pmi_nmake_index")
    m2 = _m(mm, "cn_m2_basic_currency_same")
    gdp = _m(mm, "cn_gdp_sum_same")
    sh = _m(mm, "sh000001")
    hs300 = _m(mm, "sh000300")
    chinext = _m(mm, "sz399006")
    star50 = _m(mm, "sh000688")
    hsi = _m(mm, "hkHSI")
    hstech = _m(mm, "hkHSTECH")
    sp500 = _m(mm, "usSP500")
    ixic = _m(mm, "usIXIC")

    etf_snapshot = _etf_brief(national_team_etfs)

    catalog: list[dict[str, Any]] = [
        # === 模块一：利率、债券与美联储 (1-8) ===
        {
            "id": "real_yield_and_gold",
            "title": "实际利率（TIPS）与黄金定价：为什么金价最怕“实际利率上行”？",
            "category": "利率与美联储",
            "formula": "名义利率 ≈ 实际利率（TIPS） + 盈亏平衡通胀预期（Breakeven）",
            "point": "实际利率是扣除通胀预期后的真实资金回报率（市场常用美国 10 年期 TIPS 收益率衡量）。黄金本身不产生利息，持有黄金的“机会成本”就是无风险实际利率。",
            "line": "实际利率上升 → 持有生息美债的真实回报变高 → 无息资产黄金承压；反之实际利率下行或降息预期升温 → 黄金估值抬升。但若避险情绪或央行购金占主导，金价也可能与实际利率短期脱钩。",
            "capital_source": "欧美黄金 ETF（GLD/IAU）个人与机构申购资金、宏观对冲基金杠杆保证金、新兴市场央行外汇储备。",
            "operator": "伦敦 LBMA 黄金做市银行、COMEX 期货宏观/CTA 基金、全球资管配置盘与各国央行外储部门。",
            "playbook": "实际利率上行时，欧美配置盘减持黄金 ETF 换入高息 TIPS，CTA 同步在 COMEX 削减期金多头；而央行外储则忽略短期利率波动，逢低在伦敦场外现货市场持续分批吸筹。",
            "today_analysis": (
                f"今日 FRED 官方数据：美国 10Y 名义国债收益率 {_fmt(us10y, '%')}，10Y TIPS 实际利率 {_fmt(tips10y, '%')}，"
                f"10Y 通胀预期 {_fmt(t10yie, '%')}。同期伦敦现货黄金报 {_fmt(xau, ' 美元/盎司')}，美元指数 DXY 报 {_fmt(dxy)}。"
                f"观察金价在当前实际利率水平下的韧性，是判断“情绪反弹”还是“趋势定价切换”的关键。"
            ),
            "watch_signal": "重点跟踪未来 1–2 周 10Y TIPS 能否回落，以及美联储货币政策声明对利率路径的措辞变化。",
            "related_metrics": ["tips10y", "us10y", "t10yie", "xau", "dxy"],
            "related_news": _pick_news(announcements, ["monetary", "rate", "fed", "inflation", "货币", "利率"]),
        },
        {
            "id": "yield_curve_spread",
            "title": "收益率曲线与 10Y–2Y 利差：债券市场如何提前定价经济周期？",
            "category": "利率与美联储",
            "formula": "期限利差 = 10年期国债收益率 − 2年期国债收益率",
            "point": "正常情况下，借钱时间越长风险越大，10 年期利率高于 2 年期（正斜率）。当 2 年期高于 10 年期称为“倒挂”，往往意味着短期紧缩过猛、市场押注未来增长放缓或被迫降息。",
            "line": "2Y 紧跟央行政策利率预期，10Y 反映长期增长与通胀预期。曲线“牛陡”（短端降得更快）常对应降息预期升温；“熊陡”（长端升得更快）则常对应财政赤字担忧或再通胀预期。",
            "capital_source": "商业银行存款配置盘、全球险资/养老金长钱、宏观对冲基金的期货保证金与 Repo 杠杆资金。",
            "operator": "债券巨头（如 PIMCO/BlackRock）利率团队、华尔街一级交易商利率台、全球宏观对冲基金。",
            "playbook": "通过“做陡/做平”久期中性组合交易（例如买 2Y 美债期货同时卖 10Y 美债期货，或利用利率互换 IRS），在不赌单边涨跌的情况下专门博弈 2Y 与 10Y 利差变化。",
            "today_analysis": (
                f"今日 FRED 官方数据：美国 10Y 为 {_fmt(us10y, '%')}，2Y 为 {_fmt(us2y, '%')}，"
                f"10Y–2Y 利差为 {_fmt(t10y2y, '%')}（口径 {t10y2y.get('as_of') or '--'}），标普 500 报 {_fmt(sp500)}。"
                f"结合长短端各自的变动方向，可迅速分辨当前曲线是在交易“增长放缓”还是“通胀/赤字溢价”。"
            ),
            "watch_signal": "观察利差变动由 2Y 还是 10Y 主导：2Y 急跌利好成长股，10Y 急升往往压制估值。",
            "related_metrics": ["us10y", "us2y", "t10y2y", "usSP500"],
            "related_news": _pick_news(announcements, ["federal reserve", "discount", "rate", "yield", "treasury"]),
        },
        {
            "id": "fisher_effect_breakeven",
            "title": "费雪效应与盈亏平衡通胀率（Breakeven）：市场真相信通胀降下来了吗？",
            "category": "利率与美联储",
            "formula": "盈亏平衡通胀率（T10YIE） = 10Y 名义美债 − 10Y TIPS 实际利率",
            "point": "费雪效应指出名义利率包含“实际回报”和“通胀补偿”两部分。用同期限普通国债减去通胀保值债券（TIPS）收益率，就得到真金白银交易出来的未来 10 年平均通胀预期。",
            "line": "油价飙升或关税预期升温 → Breakeven 走高 → 若高于美联储 2% 目标过多，央行不敢轻易降息 → 利率高位停留更久（Higher for Longer）。",
            "capital_source": "需要对抗通胀负债的养老金/捐赠基金、通胀挂钩债券基金（TIPS ETF）以及宏观相对价值基金资金。",
            "operator": "大型资管固收通胀交易台、投行通胀衍生品做市商与宏观对冲基金。",
            "playbook": "当油价或关税推升通胀风险时，交易台买入 TIPS 并同步做空同期限名义美债（或直接买入通胀互换 CPI Swap），把 Breakeven 价差直接推高。",
            "today_analysis": (
                f"今日 FRED 官方序列显示，美国 10Y 通胀预期（T10YIE）为 {_fmt(t10yie, '%')}，"
                f"对比 10Y 名义 {_fmt(us10y, '%')} 与 TIPS {_fmt(tips10y, '%')}，同期 WTI 原油报 {_fmt(wti, ' 美元/桶')}。"
                f"这一指标比民意调查更及时，能直接检验市场对通胀黏性的真实定价。"
            ),
            "watch_signal": "若 T10YIE 突破 2.4%–2.5% 区间，往往意味着市场开始担忧二次通胀。",
            "related_metrics": ["t10yie", "us10y", "tips10y", "wti"],
            "related_news": _pick_news(announcements, ["inflation", "fed", "monetary", "oil", "tariff"]),
        },
        {
            "id": "taylor_rule",
            "title": "泰勒规则（Taylor Rule）：美联储如何在“控通胀”与“保就业”之间做算术？",
            "category": "利率与美联储",
            "formula": "合意政策利率 = 中性实际利率 + 通胀 + 0.5×(通胀缺口) + 0.5×(产出/就业缺口)",
            "point": "美联储拥有“充分就业 + 物价稳定（2%通胀）”双重使命。泰勒规则把央行决策量化成公式：通胀越高于目标、经济越过热，政策利率就越应该高于中性水平。",
            "line": "非农就业或 CPI 超预期走强 → 泰勒规则隐含利率上移 → 2Y 美债迅速上行 → 美元指数走强、风险资产承压；反之就业显著降温则打开降息空间。",
            "capital_source": "货币市场基金（MMF）巨量短期资金、商业银行司库资金及短期利率期货（SOFR/Fed Funds）杠杆盘。",
            "operator": "美联储 FOMC 制定基准利率；芝商所（CME）短端利率交易员与量化新闻算法在数据公布毫秒内重定价。",
            "playbook": "非农或 CPI 公布的瞬间，算法与宏观台立刻交易 CME 联邦基金期货和 SOFR 期货，把未来 6–12 次会议的加减息概率重新定价，并同步传导至 2Y 美债和美元。",
            "today_analysis": (
                f"当前美国 2Y 国债收益率报 {_fmt(us2y, '%')}，10Y 通胀预期 {_fmt(t10yie, '%')}，"
                f"美元指数 DXY 报 {_fmt(dxy)}。2Y 国债是市场对未来两年联邦基金利率路径最灵敏的投票器。"
            ),
            "watch_signal": "每月首个周五的 BLS 非农就业数据与月度 CPI 是触发 2Y 美债重定价的两大核心锚。",
            "related_metrics": ["us2y", "t10yie", "dxy", "usSP500"],
            "related_news": _pick_news(announcements, ["jobs", "employment", "federal reserve", "monetary", "economy"]),
        },
        {
            "id": "qe_and_qt",
            "title": "量化宽松（QE）与缩表（QT）：央行的“印钞机”和“抽水机”",
            "category": "利率与美联储",
            "formula": "央行扩表（买债）→ 投放准备金流动性；央行缩表（到期不续）→ 回收市场流动性",
            "point": "当政策利率降到接近 0 时，央行直接下场买长债压低长端利率，称为 QE；经济过热或通胀高企时，让到期国债不再续作以回收美元流动性，称为 QT。",
            "line": "QT 推进 → 银行体系准备金下降 → 市场边际流动性收紧 → 高估值科技股与加密资产对流动性收缩最为敏感；一旦央行放缓或停止 QT，风险偏好往往率先修复。",
            "capital_source": "美联储凭信用创造的基础货币（银行准备金）与隔夜逆回购池（ON RRP）中的货币基金闲置现金。",
            "operator": "纽约联储公开市场操作台（SOMA Desk）、一级交易商及大型货币市场基金。",
            "playbook": "QE 期间纽约联储直接从一级交易商手中买走长债与 MBS、注入银行准备金，逼迫私营资金向风险资产外溢；QT 期间设置月度到期不续上限，让私人市场重新吸收国债供给。",
            "today_analysis": (
                f"观察高流动性敏感资产的今日快照：纳斯达克综合报 {_fmt(ixic)}，比特币 BTC 报 {_fmt(btc, ' 美元')}，"
                f"VIX 报 {_fmt(vix)}，美国 10Y 收益率报 {_fmt(us10y, '%')}。"
            ),
            "watch_signal": "关注美联储 FOMC 声明中关于“资产负债表缩减节奏（Balance Sheet Runoff）”的任何措辞调整。",
            "related_metrics": ["us10y", "usIXIC", "btc", "vix"],
            "related_news": _pick_news(announcements, ["federal reserve", "monetary", "balance", "bank", "discount"]),
        },
        {
            "id": "dot_plot_forward_guidance",
            "title": "点阵图与前瞻指引：为什么美联储还没动手，市场就已经涨跌完了？",
            "category": "利率与美联储",
            "formula": "资产价格变化 = 实际结果 − 市场事前一致预期（预期差）",
            "point": "现代央行最重要的工具往往不是“今天加减息 25bp”，而是“前瞻指引”——通过议息声明、新闻发布会和季度点阵图管理市场对未来 1–3 年利率的预期。",
            "line": "会议结果符合预期但点阵图上移（鹰派）→ 利率预期重定价 → 债跌股承压；若措辞转鸽 → 即使本次按兵不动，市场也会提前交易降息周期。",
            "capital_source": "全球跨资产多策略基金、投行自营/做市资本以及事件驱动型期权买方资金。",
            "operator": "FOMC 主席与票委释放口径；全球利率期权台、事件交易算法与跨资产宏观团队即时交易。",
            "playbook": "会议前通过买入短期跨式期权或缩减净敞口对冲不确定性；声明与点阵图落地后，按“中位数较上季偏移 bp 数”快速调仓利率曲线、美元与股指期货，往往在 30 分钟内完成首轮定价。",
            "today_analysis": (
                f"今日 2Y 美债 {_fmt(us2y, '%')}、10Y 美债 {_fmt(us10y, '%')} 与 VIX {_fmt(vix)} 共同刻画了市场当前的利率预期与不确定性溢价。"
            ),
            "watch_signal": "留意美联储官网最新发布的货币政策声明与贴现率会议纪要，分辨措辞边际偏鹰还是偏鸽。",
            "related_metrics": ["us2y", "us10y", "vix", "dxy"],
            "related_news": _pick_news(announcements, ["minutes", "federal reserve", "monetary", "discount", "rate"]),
        },
        {
            "id": "term_premium_fiscal",
            "title": "期限溢价（Term Premium）与财政赤字：为何长债收益率有时不听央行的话？",
            "category": "利率与美联储",
            "formula": "长端国债收益率 = 未来短期利率预期均值 + 期限溢价（Term Premium）",
            "point": "买 10 年期国债不仅要猜央行未来利率，还要承担 10 年间的通胀不确定性和财政发债供给冲击，这部分额外补偿就是“期限溢价”。",
            "line": "财政赤字扩大 / 国债供给激增 → 投资者要求更高的期限溢价 → 即使短期利率不动甚至下降，10Y 美债收益率仍可能居高不下，压制全球长久期资产估值。",
            "capital_source": "外国央行外储、国内养老金/险资配置盘、对冲基金基差套利资金（Basis Trade），对手方是美国财政部发债融资需求。",
            "operator": "美国财政部（决定季度发债久期结构）、一级交易商（强制兜底拍卖）以及海外/本土长期债市买方。",
            "playbook": "当财政部增加 10Y/30Y 长债拍卖规模而海外央行减少净买入时，边际买家（对冲基金和资管）会在拍卖前压低债价（推高收益率）以索取更高的期限溢价补偿。",
            "today_analysis": (
                f"今日美国 10Y 名义利率 {_fmt(us10y, '%')}，2Y 利率 {_fmt(us2y, '%')}，10Y–2Y 利差 {_fmt(t10y2y, '%')}。"
                f"当长端利率维持高位而通胀预期（{_fmt(t10yie, '%')}）相对稳定时，往往说明实际利率或期限溢价在起主导作用。"
            ),
            "watch_signal": "关注美国财政部季度发债规模公告（QRA）及长端美债拍卖的认购倍数。",
            "related_metrics": ["us10y", "us2y", "t10y2y", "tips10y"],
            "related_news": _pick_news(announcements, ["treasury", "debt", "fiscal", "federal reserve", "yield"]),
        },
        {
            "id": "dcf_denominator_tech",
            "title": "估值分母端（DCF）：10Y 美债收益率如何牵动纳斯达克与恒生科技？",
            "category": "利率与美联储",
            "formula": "股票内在价值 = Σ [ 未来现金流 ÷ (1 + 无风险利率 + 风险溢价)^t ]",
            "point": "科技与成长股的大部分盈利兑现在遥远的未来（久期长）。在现金流折现（DCF）模型中，10Y 美债收益率作为全球无风险利率基准位于分母端。",
            "line": "10Y 美债收益率快速飙升 → 折现率抬高 → 远期盈利折现价值缩水 → 纳斯达克与港股恒生科技等高估值成长板块承压；反之利率回落时成长股弹性最大。",
            "capital_source": "全球成长型共同基金、科技主题 ETF（QQQ/恒生科技 ETF）以及跨市场长短仓科技对冲基金资金。",
            "operator": "欧美多头资管成长风格基金经理、香港离岸外资投行研究/交易台及量化风格轮动模型。",
            "playbook": "当 10Y 美债收益率急升时，跨资产模型自动下调高 PE/长久期科技股权重、切往高现金流价值股或短债；港股因联系汇率与离岸外资定价，分母端收缩往往反应更剧烈。",
            "today_analysis": (
                f"今日美国 10Y 收益率报 {_fmt(us10y, '%')}，纳斯达克综合报 {_fmt(ixic)}，恒生科技报 {_fmt(hstech)}，"
                f"标普 500 报 {_fmt(sp500)}。港股因联系汇率制，受美债分母端传导尤为直接。"
            ),
            "watch_signal": "当 10Y 美债单周波动超过 15–20bp 时，重点观察纳指与恒生科技的估值弹性反应。",
            "related_metrics": ["us10y", "usIXIC", "hkHSTECH", "usSP500"],
            "related_news": _pick_news(announcements, ["rate", "fed", "tech", "market", "sec"]),
        },

        # === 模块二：中国货币政策与信用体系 (9-15) ===
        {
            "id": "lpr_transmission",
            "title": "LPR 报价与货币政策传导：央行如何影响房贷与企业融资成本？",
            "category": "中国货币政策",
            "formula": "LPR = 央行主要政策利率（7天逆回购） + 商业银行报价加点",
            "point": "LPR（贷款市场报价利率）是中国贷款定价的锚：1 年期主要影响企业流动资金与消费贷，5 年期以上主要对应房贷与中长期贷款。",
            "line": "央行降息或降准 → 银行负债成本下降 → LPR 下调 → 居民月供与企业财务费用减轻 → 刺激信贷与消费投资。若银行净息差承压，政策向 LPR 的传导会出现时滞。",
            "capital_source": "商业银行吸收的居民与企业存款、同业存单（NCD）融资以及央行再贷款/公开市场投放资金。",
            "operator": "中国人民银行定锚 7 天逆回购利率，全国银行间同业拆借中心（CFETS）汇总 20 家报价行（大行+股份行+城商行）报价。",
            "playbook": "央行先调降政策利率或引导存款挂牌利率下行以保护银行息差，随后报价行在每月 20 日下调加点压低 LPR，存量房贷在重定价日批量下调，从而向实体传导。",
            "today_analysis": (
                f"最新中国 1 年期 LPR 为 {_fmt(lpr1, '%')}，5 年期以上 LPR 为 {_fmt(lpr5, '%')}（口径 {lpr1.get('as_of') or '--'}）。"
                f"对比同期 CPI 同比 {_fmt(cpi, '%')} 与制造业 PMI {_fmt(pmi)}，低通胀环境下实际融资成本（LPR − CPI）的变化是政策观察重点。"
            ),
            "watch_signal": "每月 20 日 09:00 关注 CFETS 公布的 LPR 报价，以及央行此前公开市场操作利率是否先行调整。",
            "related_metrics": ["cn_lpr_lpr1y", "cn_lpr_lpr5y", "cn_cpi_national_same", "cn_pmi_make_index"],
            "related_news": _pick_news(announcements, ["人民银行", "pboc", "货币", "存单", "利率"]),
        },
        {
            "id": "m2_and_liquidity",
            "title": "广义货币 M2 与“货币活化”：钱印出来了，为什么物价没涨？",
            "category": "中国货币政策",
            "formula": "费雪交易方程式：M × V = P × Y（货币量 × 流通速度 = 物价 × 实际产出）",
            "point": "M2 包含流通中现金与各类存款。但货币多不等于马上通胀——如果居民和企业把钱存在定期账户里不消费、不投资，货币流通速度 V 下降，宽货币就难以转化为物价上涨。",
            "line": "央行投放基础货币 → 商业银行放贷派生 M2 → 若实体信心不足导致资金定期化（V 偏低）→ CPI 低位徘徊；当财政发力或预期改善带动 V 回升，企业盈利才会明显修复。",
            "capital_source": "商业银行信用派生形成的广义存款池（居民定存、企业存款、非银存款）与财政转移支付资金。",
            "operator": "商业银行信贷部负责“放贷造钱”，但资金最终流向定存、理财、消费还是资本市场，取决于千千万万居民与企业财务决策。",
            "playbook": "当实体借贷需求偏弱时，银行只能通过买政府债、贴现票据完成信贷投放，资金在金融体系（大额存单、债基、货基）内循环沉淀，表现为债牛强于物价与顺周期股市。",
            "today_analysis": (
                f"国内最新 M2 同比增速为 {_fmt(m2, '%')}（口径 {m2.get('as_of') or '--'}），"
                f"同期 CPI 同比 {_fmt(cpi, '%')}，制造业 PMI {_fmt(pmi)}，上证指数报 {_fmt(sh)}。"
                f"这是观察“宽货币能否向实体需求有效传导”的核心对照组。"
            ),
            "watch_signal": "持续跟踪 CPI 同比能否温和回升，以及社融、PMI 订单分项是否同步改善。",
            "related_metrics": ["cn_m2_basic_currency_same", "cn_cpi_national_same", "cn_pmi_make_index", "sh000001"],
            "related_news": _pick_news(announcements, ["人民银行", "统计局", "金融稳定", "货币", "存单"]),
        },
        {
            "id": "rrr_money_multiplier",
            "title": "存款准备金率（RRR）与货币乘数：央行“降准”究竟释放了什么？",
            "category": "中国货币政策",
            "formula": "广义货币 M2 = 基础货币（B） × 货币乘数（m）",
            "point": "商业银行吸收 100 元存款，必须按比例把一部分上交央行锁起来（法定准备金），剩下的才能放贷。降准就是调低这个锁定比例，让银行手里立刻多出可贷资金并放大货币乘数。",
            "line": "央行宣布降准 → 释放长期低成本流动性、缓解银行息差压力 → 配合政府债发行与信贷投放 → 短期往往提振银行、券商及顺周期板块情绪。",
            "capital_source": "商业银行原本冻结在央行账户里的法定存款准备金（超低息长钱），解冻后转为可自由支配的超额准备金。",
            "operator": "中国人民银行宣布比例调整；国有大行与股份制银行资金营运中心承接解冻资金。",
            "playbook": "银行拿到零成本解冻长钱后，首要用于置换到期的高息中期借贷便利（MLF）、承接财政部发行的国债/地方债，其次增加对实体的信贷供给或在银行间市场拆出流动性。",
            "today_analysis": (
                f"当前中国 M2 同比 {_fmt(m2, '%')}，1Y/5Y LPR 分别为 {_fmt(lpr1, '%')}/{_fmt(lpr5, '%')}，"
                f"沪深 300 报 {_fmt(hs300)}。降准属于“总量型数量工具”，通常与公开市场投放配合使用。"
            ),
            "watch_signal": "关注央行行长或货币政策委员会例会公告中是否出现“择机降准降息”或“保持流动性充裕”等表述。",
            "related_metrics": ["cn_m2_basic_currency_same", "cn_lpr_lpr1y", "sh000300", "sh000001"],
            "related_news": _pick_news(announcements, ["人民银行", "pboc", "货币", "金融稳定"]),
        },
        {
            "id": "omo_and_mlf",
            "title": "公开市场操作（OMO）与利率走廊：央行如何每天管住短期资金面？",
            "category": "中国货币政策",
            "formula": "银行间短期利率（DR007）围绕 7 天逆回购利率波动",
            "point": "央行每天早上 09:00 通过 7 天逆回购（向银行借出短期钱）吞吐流动性，就像城市供水系统的日调节阀；MLF/买断式逆回购则负责中期流动性供给。",
            "line": "季末/税期资金偏紧 → 央行加大逆回购净投放 → 压平 DR007 波动、稳住债市；若 7 天逆回购利率本身下调，则是明确的“降息”政策信号，随后通常会传导至 LPR。",
            "capital_source": "央行基础货币短期投放，以及大行作为“一级出钱方”向中小银行和非银机构传导的银行间质押式回购资金。",
            "operator": "央行公开市场业务操作室、公开市场一级交易商（主要国有大行与头部券商）及非银固收交易员。",
            "playbook": "每个交易日早间通过固定利率数量招标精准对冲缴税、发债缴款与跨季缺口；若资金利率偏离走廊，央行用临时正/逆回购或买断式逆回购削峰填谷，防止债市过度加杠杆空转。",
            "today_analysis": (
                f"国内 1Y LPR 当前报 {_fmt(lpr1, '%')}，5Y LPR 报 {_fmt(lpr5, '%')}，离岸人民币 USDCNH 报 {_fmt(usdcnh)}。"
                f"央行在调节短期流动性时，也需兼顾汇率平稳与防资金空转。"
            ),
            "watch_signal": "每个交易日 09:00 央行官网公开市场业务交易公告是观察国内资金面松紧的第一窗口。",
            "related_metrics": ["cn_lpr_lpr1y", "cn_lpr_lpr5y", "usdcnh"],
            "related_news": _pick_news(announcements, ["人民银行", "pboc", "货币", "存单"]),
        },
        {
            "id": "credit_impulse",
            "title": "信用脉冲（Credit Impulse）：为什么股市看重“信贷增量的二阶变化”？",
            "category": "中国货币政策",
            "formula": "信用脉冲 = 新增信贷（社融增量）占 GDP 比重的变化量",
            "point": "经济增长看的是“新增支出”，而新增支出高度依赖“新增借贷”。哪怕信贷总量还在增长，只要新增速度放缓，经济体感也会偏冷；反之只要新增信用触底反弹，风险资产往往提前拐头。",
            "line": "政府债加速发行 + 企业中长期贷款回暖 → 信用脉冲触底回升 → 领先制造业 PMI 与企业盈利 1–2 个季度 → A 股与港股盈利预期改善。",
            "capital_source": "政府专项债/特别国债财政融资、银行表内对公与按揭信贷，以及企业债券/委托贷款等社融渠道。",
            "operator": "财政部与地方政府（发债加杠杆）、政策性银行与商业银行（放贷扩张）、全球宏观买方（交易二阶拐点）。",
            "playbook": "宏观资金在社融增量同比见底回升初期就提前布局顺周期股、工业金属（铜）与港股；若仅靠政府债单脚支撑而企业中长贷缺席，资金则更倾向做波段而非长持。",
            "today_analysis": (
                f"当前中国制造业 PMI 为 {_fmt(pmi)}，GDP 累计同比 {_fmt(gdp, '%')}，M2 同比 {_fmt(m2, '%')}，"
                f"上证指数 {_fmt(sh)}、恒生指数 {_fmt(hsi)}。"
            ),
            "watch_signal": "每月 10–15 日关注央行公布的社融结构，重点看“居民中长期贷款”与“企业中长期贷款”占比。",
            "related_metrics": ["cn_pmi_make_index", "cn_gdp_sum_same", "cn_m2_basic_currency_same", "sh000001"],
            "related_news": _pick_news(announcements, ["人民银行", "统计局", "经济", "金融稳定"]),
        },
        {
            "id": "m1_m2_scissors",
            "title": "M1–M2 剪刀差：一眼看穿企业手里有钱是准备“花”还是“躺平”",
            "category": "中国货币政策",
            "formula": "M1–M2 剪刀差 = M1 同比增速 − M2 同比增速",
            "point": "M1 主要是现金和活期存款（随时准备拿去发工资、买原料、投资），M2 还包含定期存款。剪刀差走负（M1 远低于 M2）说明资金都在定存里沉淀；剪刀差收窄或转正说明企业开始把钱转成活期准备扩张。",
            "line": "M1–M2 剪刀差持续向上修复 → 实体交易活跃度提升 → 往往与 A 股顺周期、消费板块及 PPI 见底高度共振。",
            "capital_source": "企业经营现金流、居民购房首付向房企活期账户的转移资金，以及财政资金拨付到实体账户的活水。",
            "operator": "实体企业 CFO（决定活期备货还是转定存理财）、居民购房与消费群体，以及跟踪剪刀差的权益配置机构。",
            "playbook": "当剪刀差处于深度负值区，机构偏好高股息与纯债资产；一旦企业活期存款与商品房销售同步抬头带动剪刀差拐点，公募与外资会系统性切换至消费、周期与成长板块。",
            "today_analysis": (
                f"最新 M2 同比 {_fmt(m2, '%')}，CPI 同比 {_fmt(cpi, '%')}，沪深 300 报 {_fmt(hs300)}。"
                f"把货币增速与物价、PMI（{_fmt(pmi)}）放在一起看，可以避免被单一总量指标误导。"
            ),
            "watch_signal": "观察未来几个月的金融数据中，活期存款增速是否随财政与消费政策发力而抬头。",
            "related_metrics": ["cn_m2_basic_currency_same", "cn_cpi_national_same", "sh000300"],
            "related_news": _pick_news(announcements, ["人民银行", "统计局", "货币", "存单"]),
        },
        {
            "id": "lender_of_last_resort",
            "title": "央行的“最后贷款人”与金融稳定：为什么监管报告比小道消息重要？",
            "category": "中国货币政策",
            "formula": "流动性危机 ≠ 资不抵债，但挤兑会把流动性危机变成系统性危机",
            "point": "银行天然存在“借短贷长”的期限错配。当市场恐慌引发挤兑时，只有央行能无上限提供紧急流动性充当“最后贷款人”，防止单个机构风险演变成系统性金融危机。",
            "line": "金融稳定评估与宏观审慎监管 → 提前处置中小金融机构、地产或影子银行风险 → 降低尾部恐慌概率 → 稳定权益市场估值中枢。",
            "capital_source": "央行紧急再贷款/贴现窗口资金、存款保险基金、财政注资以及美联储 BTFP/贴现窗口等危机流动性池。",
            "operator": "各国央行金融稳定部门、财政部、存款保险机构（如 FDIC）与系统重要性银行接管团队。",
            "playbook": "出现机构挤兑时，监管通常在周末快速宣布全额兜底存款、定向提供抵押流动性工具并由大行承接资产，第一时间切断跨机构信用传染链，安抚周一开盘的金融市场。",
            "today_analysis": (
                f"今日 VIX 报 {_fmt(vix)}，上证指数 {_fmt(sh)}，恒生指数 {_fmt(hsi)}。"
                f"判断金融体系健康度应直接查阅央行《中国金融稳定报告》及美联储监管公告，而非轻信市场传闻。"
            ),
            "watch_signal": "留意中国人民银行与美联储关于银行资本充足率、存款保险及金融稳定的官方发布。",
            "related_metrics": ["vix", "sh000001", "hkHSI"],
            "related_news": _pick_news(announcements, ["金融稳定", "bank", "stability", "sec", "存单"]),
        },

        # === 模块三：汇率、国际金融与跨境流动 (16-21) ===
        {
            "id": "impossible_trinity_fx",
            "title": "蒙代尔“不可能三角”与离岸人民币（USDCNH）汇率定价",
            "category": "汇率与国际金融",
            "formula": "货币政策独立性 + 汇率稳定 + 资本自由流动，三者不可兼得",
            "point": "一个经济体不可能同时拥有完全独立的货币政策、固定汇率和完全自由的跨境资本流动。中美利差扩大时，汇率往往成为吸收外部冲击的“减压阀”。",
            "line": "美债收益率走高 / DXY 走强 → 中美利差走阔 → USDCNH 上行（人民币承压）→ 央行通过中间价逆周期调节或离岸央票稳汇率，同时平衡国内降息空间。",
            "capital_source": "外贸企业结售汇头寸、离岸人民币资金池（香港 CNH 存款）、跨国热钱及商业银行外汇自营头寸。",
            "operator": "央行与外汇交易中心（定中间价、发离岸央票）、国有大行离岸分支行、海外宏观对冲基金外汇台。",
            "playbook": "当做空人民币力量升温时，央行通过偏强中间价锚定预期，配合发行香港离岸央票收紧 CNH 流动性、抬高空头隔夜拆借成本，同时大行在关键整数关口提供美元流动性平滑波动。",
            "today_analysis": (
                f"今日离岸人民币 USDCNH 报 {_fmt(usdcnh)}，美元指数 DXY 报 {_fmt(dxy)}，"
                f"美国 10Y 国债收益率报 {_fmt(us10y, '%')}，恒生科技报 {_fmt(hstech)}。"
            ),
            "watch_signal": "同时盯住 DXY 强弱、每日 09:15 人民币中间价偏离度以及美方贸易公告。",
            "related_metrics": ["usdcnh", "dxy", "us10y", "hkHSTECH"],
            "related_news": _pick_news(announcements, ["tariff", "trade", "ustr", "bis", "人民银行"]),
        },
        {
            "id": "dollar_smile",
            "title": "美元微笑理论（Dollar Smile）：为什么美国大好或全球大乱时，美元都会涨？",
            "category": "汇率与国际金融",
            "formula": "美元强 = 左端（全球避险潮） ∪ 右端（美国经济一枝独秀）；美元弱 = 中间（全球同步温和复苏）",
            "point": "美元同时具备“全球头号避险货币”和“高息增长资产”双重身份，所以 DXY 走势像一张笑脸：全球恐慌时涨，美国经济独强时也涨，只有全球非美经济同步复苏时美元才明显走弱。",
            "line": "DXY 持续走强 → 以美元计价的黄金、原油、铜承受汇率折算压力，新兴市场资金外流；DXY 转弱 → 港股、A 股外资回流与大宗商品往往迎来顺风。",
            "capital_source": "全球离岸美元债务主体、跨国企业美元现金储备、新兴市场外资配置基金以及美元货币市场基金。",
            "operator": "跨国银行外汇做市台（伦敦/纽约）、全球宏观基金及跨国企业财资中心。",
            "playbook": "恐慌期（微笑左端）海外机构急于回补美元债务与囤积美债现金，被动推升美元；繁荣期（微笑右端）全球资本涌入美股与高息美债；只有全球共振复苏时资金才外溢至非美资产压低美元。",
            "today_analysis": (
                f"今日美元指数 DXY 报 {_fmt(dxy)}，VIX 报 {_fmt(vix)}，伦敦现货金报 {_fmt(xau, ' 美元/盎司')}，"
                f"离岸人民币 USDCNH 报 {_fmt(usdcnh)}。"
            ),
            "watch_signal": "结合 VIX 与美债收益率，判断当前 DXY 变动属于微笑曲线的“避险端”还是“增长/利差端”。",
            "related_metrics": ["dxy", "vix", "xau", "usdcnh"],
            "related_news": _pick_news(announcements, ["dollar", "economy", "fed", "global", "cnbc"]),
        },
        {
            "id": "interest_rate_parity",
            "title": "利率平价与中美利差：跨国热钱到底在算什么账？",
            "category": "汇率与国际金融",
            "formula": "远期汇率贴水/升水率 ≈ 本外币无风险利差",
            "point": "如果美元存款利率显著高于人民币利率，资金天然有动力换美元吃高息；但在套期保值锁汇后，远期汇率的升贴水会抹平大部分无风险套利空间，这就是抛补利率平价。",
            "line": "美国 10Y/2Y 收益率上行 → 中美利差倒挂加深 → 外资买国内债券的锁汇成本/收益变化 → 传导至 USDCNH 即期与掉期点。",
            "capital_source": "跨国商业银行美元/人民币同业资金、海外主权/资管机构（通过债券通）以及跨国企业外汇套保资金。",
            "operator": "外资大行外汇掉期（FX Swap）交易台、跨国套利基金与离岸债券投资者。",
            "playbook": "当离岸外汇掉期点偏离理论利差时，外资用美元做掉期换成人民币买入国内同业存单或短债并锁死远期汇率，赚取无汇率风险的综合美元超额收益。",
            "today_analysis": (
                f"今日美国 10Y 收益率 {_fmt(us10y, '%')}、2Y 收益率 {_fmt(us2y, '%')}，"
                f"对比中国 1Y LPR {_fmt(lpr1, '%')}，离岸人民币 USDCNH 报 {_fmt(usdcnh)}。"
            ),
            "watch_signal": "关注美债 2Y 收益率是否见顶回落——一旦美债短端下行，中美利差压力将率先缓解。",
            "related_metrics": ["us2y", "us10y", "cn_lpr_lpr1y", "usdcnh"],
            "related_news": _pick_news(announcements, ["rate", "monetary", "人民银行", "fed"]),
        },
        {
            "id": "carry_trade_unwind",
            "title": "套息交易（Carry Trade）与平仓踩踏：低息货币为何能引爆全球闪崩？",
            "category": "汇率与国际金融",
            "formula": "套息收益 = 高息资产回报 − 低息货币融资成本 + 汇率变动",
            "point": "对冲基金常借入低息货币（如日元、瑞郎），换成美元去买美股科技股或高息美债。平时每天稳稳吃利差，但一旦低息货币央行意外加息或 VIX 飙升，汇率暴涨会瞬间吞噬全年利息，触发集中平仓。",
            "line": "低息货币急升 / 波动率飙升 → 杠杆资金被迫同步抛售美股、加密、商品换回融资货币 → 出现无差别的跨资产短期暴跌（流动性踩踏）。",
            "capital_source": "通过投行主经纪商（PB）或外汇衍生品融入的低息货币杠杆资金（日元/瑞郎拆借）及日本本土渡边太太保证金。",
            "operator": "全球宏观对冲基金、系统化外汇 CTA 基金及跨国银行自营套息台。",
            "playbook": "平时滚动借入短期日元、买入高息新兴市场债或美股科技股；一旦日央行转鹰或 VIX 跳升突破风控阈值，止损单集中卖出风险资产并抢购日元还债，形成“日元暴涨↔风险资产暴跌”负反馈。",
            "today_analysis": (
                f"今日 VIX 报 {_fmt(vix)}，纳斯达克 {_fmt(ixic)}，比特币 {_fmt(btc, ' 美元')}，DXY 报 {_fmt(dxy)}。"
                f"高杠杆套息交易最怕的不是慢跌，而是波动率突然跳升。"
            ),
            "watch_signal": "当 VIX 快速拉升至 25 以上且 DXY 与风险资产剧烈联动时，警惕套息盘集中去杠杆。",
            "related_metrics": ["vix", "dxy", "usIXIC", "btc"],
            "related_news": _pick_news(announcements, ["global", "market", "rate", "fed", "cnbc"]),
        },
        {
            "id": "balance_of_payments",
            "title": "国际收支（BOP）：贸易顺差这么大，为什么汇率还会波动？",
            "category": "汇率与国际金融",
            "formula": "国际收支 = 经常账户（贸易顺逆差） + 资本与金融账户（跨境投资/结汇意愿）",
            "point": "出口赚回来的美元（经常账户顺差）只是汇率供给的一半；如果出口企业选择把美元留在海外吃高息不结汇，或者资本项下外资流出，短期内市场依然会出现美元供不应求。",
            "line": "中美利差高 → 企业结汇意愿下降 → 顺差对汇率的支撑减弱；一旦美联储开启降息或国内资产赚钱效应回升 → 积压的待结汇美元集中回流 → 人民币快速走强。",
            "capital_source": "出口制造业赚取的贸易外汇收入（经常项）与跨国直接投资（FDI）/证券投资资金（资本项）。",
            "operator": "外贸企业财务部门（决定何时结汇）、跨国银行代客结售汇台与跨境组合投资机构。",
            "playbook": "高美元利率下，出口商把货款留在美元定存或短期美债里“延迟结汇”；一旦美元见顶回落或年底发薪刚需临近，企业集中通过远期结汇或即期抛售美元，引发汇率脉冲式升值。",
            "today_analysis": (
                f"今日离岸人民币 USDCNH 报 {_fmt(usdcnh)}，美元指数 DXY 报 {_fmt(dxy)}，"
                f"恒生指数报 {_fmt(hsi)}，上证指数报 {_fmt(sh)}。"
            ),
            "watch_signal": "关注国家外汇管理局月度银行结售汇顺逆差数据及外贸出口同比增速。",
            "related_metrics": ["usdcnh", "dxy", "hkHSI", "sh000001"],
            "related_news": _pick_news(announcements, ["trade", "export", "ustr", "人民银行", "国际"]),
        },
        {
            "id": "tariffs_and_fx_offset",
            "title": "关税、贸易管制与汇率对冲：政策冲击如何沿产业链传导？",
            "category": "汇率与国际金融",
            "formula": "进口商实际成本 = 离岸价 × (1 + 关税税率) × 汇率",
            "point": "加征关税本质上是对跨境商品征税：一方面推高进口国通胀预期，另一方面压缩出口国订单与利润。在浮动汇率下，出口国货币适度贬值往往会部分抵消关税冲击。",
            "line": "美方发布 USTR 关税或 BIS 出口管制公告 → 相关行业估值与汇率瞬时重定价 → 若引发全面贸易战担忧，则推升美国通胀预期并压制全球制造业（铜/航运/科技链）。",
            "capital_source": "全球事件驱动对冲基金、进出口供应链企业外汇套保资金以及主题/行业 ETF 资金。",
            "operator": "政府贸易部门（USTR/BIS）发布规则；外资投行宏观策略台、跨国供应链财务部与行业长短仓基金迅速定价。",
            "playbook": "政策落地前，进口商提前“抢出口”补库存，交易员买入受影响货币的看跌期权与通胀对冲头寸；公告落地后，资金按“实际税率 vs 市场预期”差额迅速对出口链、汇率与商品重定价。",
            "today_analysis": (
                f"今日 USDCNH 报 {_fmt(usdcnh)}，COMEX 铜报 {_fmt(copper, ' 美分/磅')}，"
                f"美国 10Y 通胀预期 {_fmt(t10yie, '%')}。追踪贸易政策最可靠的方式是直接看美国联邦公报（BIS/USTR）一手原文。"
            ),
            "watch_signal": "重点核对页面下方美国联邦公报（BIS / USTR）官方原文，不轻信未经证实的“关税小作文”。",
            "related_metrics": ["usdcnh", "copper", "t10yie", "hkHSTECH"],
            "related_news": _pick_news(announcements, ["ustr", "bis", "tariff", "export", "icts", "trade"]),
        },

        # === 模块四：宏观周期、通胀与大宗商品 (22-26) ===
        {
            "id": "pmi_inventory_cycle",
            "title": "采购经理人指数（PMI）与库存周期：50 荣枯线背后的扩张与收缩",
            "category": "宏观周期与商品",
            "formula": "PMI > 50 表示环比扩张；PMI < 50 表示环比收缩（注意是“环比”而非同比）",
            "point": "PMI 调研企业采购经理的订单、生产、库存和用工情况，是每月最早发布的宏观先行指标。相比综合值，看“新订单 − 产成品库存”更能提前预判企业何时开始补库。",
            "line": "PMI 连续站稳 50 上方且新订单回升 → 制造业进入主动补库 → 工业金属（铜）、顺周期股票与企业盈利弹性放大；反之低于 50 则偏防守与政策博弈。",
            "capital_source": "大宗商品贸易商营运资金、周期风格公私募股票资金以及 CTA 商品期货资金。",
            "operator": "实体制造业采购总监（形成真实订单数据）；大宗贸易巨头（嘉能可/托克等）与周期行业基金经理主导市场定价。",
            "playbook": "当“新订单−产成品库存”转正拐头时，产业端率先在期货市场买入铜、钢材等原料锁定成本，股票基金同步从防御板块切向有色、化工与机械等顺周期资产。",
            "today_analysis": (
                f"最新官方数据：中国制造业 PMI 为 {_fmt(pmi)}，非制造业 PMI 为 {_fmt(npmi)}（口径 {pmi.get('as_of') or '--'}），"
                f"COMEX 铜报 {_fmt(copper, ' 美分/磅')}，沪深 300 报 {_fmt(hs300)}。"
            ),
            "watch_signal": "每月末 09:30 国家统计局准时公布官方 PMI，重点拆解新订单与新出口订单分项。",
            "related_metrics": ["cn_pmi_make_index", "cn_pmi_nmake_index", "copper", "sh000300"],
            "related_news": _pick_news(announcements, ["统计局", "pmi", "经济", "economy", "jobs"]),
        },
        {
            "id": "cpi_phillips_curve",
            "title": "CPI、核心通胀与菲利普斯曲线：为什么央行最怕“通胀预期脱锚”？",
            "category": "宏观周期与商品",
            "formula": "菲利普斯曲线：短期内失业率越低，工资与服务通胀压力往往越大",
            "point": "CPI 衡量居民一篮子消费品价格，剔除波动剧烈的食品和能源后称为“核心 CPI”。央行更看重核心服务通胀，因为工资一旦进入“涨薪→涨价”螺旋就极难压回。",
            "line": "通胀过高（美国）→ 倒逼央行维持高利率压需求；通胀过低（中国）→ 居民推迟消费、企业实际债务负担加重，需要财政与货币协同托举内需。",
            "capital_source": "全球固收配置资金、利率期权短线交易资金及通胀敏感型股票/商品 ETF 资金。",
            "operator": "美欧央行决策层盯紧核心服务通胀；全球宏观利率台与程序化数据交易系统在 CPI 发布秒级反应。",
            "playbook": "CPI 发布日，机构会提前拆解房租、核心服务等细项预测；一旦核心环比超预期，资金第一时间抛售 2Y 美债与成长股、买入美元与短端利率看涨波动率。",
            "today_analysis": (
                f"今日对照：中国最新 CPI 同比 {_fmt(cpi, '%')}（口径 {cpi.get('as_of') or '--'}），"
                f"美国 10Y 市场通胀预期 {_fmt(t10yie, '%')}，国际油价 WTI 报 {_fmt(wti, ' 美元/桶')}。"
                f"中美当前处于截然不同的通胀象限，这正是两国货币政策分化的根源。"
            ),
            "watch_signal": "每月 9–10 日盯中国统计局 CPI/PPI，月中盯美国 BLS 核心 CPI 环比增速。",
            "related_metrics": ["cn_cpi_national_same", "t10yie", "wti", "us10y"],
            "related_news": _pick_news(announcements, ["统计局", "cpi", "inflation", "monetary", "economy"]),
        },
        {
            "id": "merrill_lynch_clock",
            "title": "美林投资时钟与“滞胀”：不同经济象限下哪类资产最占优？",
            "category": "宏观周期与商品",
            "formula": "衰退（债）→ 复苏（股）→ 过热（商品）→ 滞胀（现金/黄金）",
            "point": "美林时钟把宏观环境按“增长（上/下）× 通胀（上/下）”分成四个象限。投资者最头疼的是“滞胀”（增长停滞+通胀高企），此时股债双杀，抗通胀与避险资产相对占优。",
            "line": "识别当前所处象限 → 增长上+通胀低利好股票；增长下+通胀下利好长债；增长上+通胀上利好原油/铜；增长下+通胀上则需防守并关注黄金与现金。",
            "capital_source": "全球多资产配置基金（60/40 股债组合）、主权基金、养老金与宏观 FOF 的跨资产配置池。",
            "operator": "大型资管多资产投资委员会（CIO Office）、全天候/风险平价基金与宏观对冲基金。",
            "playbook": "按月/季评估增长与通胀象限切换，在股、债、商品、现金四大类资产间系统性再平衡；当进入滞胀象限时，传统 60/40 股债组合同时亏损，资金被迫涌向短债现金、能源与黄金。",
            "today_analysis": (
                f"今日跨资产快照：标普 500 {_fmt(sp500)}、美债 10Y {_fmt(us10y, '%')}、"
                f"WTI 原油 {_fmt(wti, ' 美元/桶')}、伦敦金 {_fmt(xau, ' 美元/盎司')}。"
                f"把股、债、油、金四者的同向/背离关系放在一起，就能反推市场正在交易哪个象限。"
            ),
            "watch_signal": "若出现“油价涨 + 美债收益率涨 + 股市跌”组合，说明市场正在定价滞胀担忧。",
            "related_metrics": ["usSP500", "us10y", "wti", "xau"],
            "related_news": _pick_news(announcements, ["economy", "growth", "inflation", "global", "统计局"]),
        },
        {
            "id": "commodities_copper_oil",
            "title": "“铜博士”与原油：大宗商品如何折射全球通胀与制造业周期？",
            "category": "宏观周期与商品",
            "formula": "铜油比（Copper/Oil）上升 → 偏增长乐观；铜油比下降 → 偏供给通胀/滞胀",
            "point": "铜广泛用于电网、AI 算力中心、建筑与新能源，对工业需求极度敏感，被称为“铜博士”；原油则直接决定运输、化工和全球 CPI 能源分项，易受地缘供给冲击。",
            "line": "油价大涨 → 推升通胀预期、制约降息；铜价走强 → 反映全球制造业补库或电气化需求改善，通常利好顺周期资产。",
            "capital_source": "能源与矿业产业链套保保证金、商品指数基金（GSCI/BCOM）配置资金与 CTA/宏观商品对冲基金资金。",
            "operator": "OPEC+ 与大型油企/矿企（供给端）、大宗商品贸易商（实物套利）、期货 CTA 与投行大宗商品做市台。",
            "playbook": "现货紧缺时期货呈“近高远低”（Backwardation），吸引 CTA 滚仓做多赚取展期收益；地缘突发冲突时，算法与期权买盘快速推高原油隐含波动率并挤空空头。",
            "today_analysis": (
                f"今日大宗快照：WTI 原油 {_fmt(wti, ' 美元/桶')}，布伦特原油 {_fmt(brent, ' 美元/桶')}，"
                f"COMEX 铜 {_fmt(copper, ' 美分/磅')}，中国制造业 PMI {_fmt(pmi)}。"
            ),
            "watch_signal": "重点观察铜强油弱（良性复苏）还是油强铜弱（滞胀压力），以及布伦特与 WTI 的价差变化。",
            "related_metrics": ["wti", "brent", "copper", "cn_pmi_make_index"],
            "related_news": _pick_news(announcements, ["oil", "energy", "trade", "economy", "统计局"]),
        },
        {
            "id": "real_vs_nominal_gdp",
            "title": "实际 GDP 与名义 GDP：为什么股市盈利体感常和实际 GDP 增速有温差？",
            "category": "宏观周期与商品",
            "formula": "名义 GDP 增速 ≈ 实际 GDP 增速 + GDP 平减指数（物价变化）",
            "point": "新闻里常报的是扣除物价后的“实际 GDP 增速”，但上市公司财报里的营收和利润、以及居民工资都是按“名义价格”结算的。如果物价平减指数为负，名义增速就会低于实际增速。",
            "line": "实际 GDP 稳健但 CPI/PPI 偏低 → 企业营收名义增速受压、盈利修复慢；一旦价格水平企稳回升（再通胀）→ 名义 GDP 弹性放大 → 股市 ROE 与盈利预期显著改善。",
            "capital_source": "全球基本面长线股权基金（Long-Only）、海外养老金/主权基金及本土公私募权益资金。",
            "operator": "买方基本面研究员与权益基金经理（按名义营收和 EPS 增速给估值）、企业管理层（按名义利润决定资本开支）。",
            "playbook": "当名义增速弱于实际增速时，基本面外资往往压低市场整体 PE、只抱团具备提价权或高分红的龙头；一旦 PPI 与平减指数转正，资金才会大举买入盈利弹性最高的顺周期与中小盘。",
            "today_analysis": (
                f"最新官方数据：中国 GDP 累计实际同比 {_fmt(gdp, '%')}（口径 {gdp.get('as_of') or '--'}），"
                f"同期 CPI 同比 {_fmt(cpi, '%')}，上证指数 {_fmt(sh)}，沪深 300 {_fmt(hs300)}。"
            ),
            "watch_signal": "除了看季度 GDP 实际增速，更要关注 CPI 与 PPI 能否同步走出低位带动名义增速回升。",
            "related_metrics": ["cn_gdp_sum_same", "cn_cpi_national_same", "sh000001", "sh000300"],
            "related_news": _pick_news(announcements, ["统计局", "gdp", "经济", "economy"]),
        },

        # === 模块五：市场定价、风险与新兴资产 (27-30) ===
        {
            "id": "vix_and_risk_premium",
            "title": "风险溢价与 VIX 波动率指数：市场恐慌是如何被定价的？",
            "category": "市场定价与风险",
            "formula": "股票预期回报 = 无风险利率 + 股权风险溢价（ERP）",
            "point": "VIX 由标普 500 期权的隐含波动率算出，反映市场对未来 30 天美股波动幅度的预期。VIX < 15 代表平静乐观，> 20 代表波动放大，> 30 往往进入恐慌抛售区间。",
            "line": "突发冲击 → VIX 飙升 → 风险预算模型自动降仓（Risk-Off）→ 权益与加密承压，资金涌向国债、美元或黄金；当 VIX 见顶回落，往往对应情绪修复窗口。",
            "capital_source": "机构期权对冲预算、波动率目标基金（Vol-Control Funds，管理数千亿美元）以及 VIX 衍生品套利资金。",
            "operator": "CBOE 期权做市商、系统化波动率控制基金与大型机构尾部风险对冲台。",
            "playbook": "市场大跌时，机构抢购标普看跌期权保护组合，推高 VIX；随后波动率控制基金按“波动率越高、股票仓位越低”的机械规则卖出股票，放大下跌；波动率见顶回落后又机械回补仓位。",
            "today_analysis": (
                f"FRED 官方最新 VIX 报 {_fmt(vix)}（口径 {vix.get('as_of') or '--'}），"
                f"标普 500 报 {_fmt(sp500)}，纳斯达克 {_fmt(ixic)}，恒生科技 {_fmt(hstech)}。"
            ),
            "watch_signal": "当 VIX 处在 18–25 敏感带时，任何超预期的非农、CPI 或政策公告都可能放大跨资产联动。",
            "related_metrics": ["vix", "usSP500", "usIXIC", "hkHSTECH"],
            "related_news": _pick_news(announcements, ["jobs", "economy", "market", "fed", "sec", "cnbc"]),
        },
        {
            "id": "credit_spread_warning",
            "title": "信用利差：为什么说债券市场比股票市场更早闻到衰退味道？",
            "category": "市场定价与风险",
            "formula": "信用利差 = 企业债（尤其是高收益垃圾债）收益率 − 同期限国债收益率",
            "point": "国债几乎无违约风险，企业债则要承担公司破产风险，两者之差就是信用利差。经济顺风时企业现金流充裕、利差极窄；一旦信用收紧或衰退临近，最脆弱的企业违约风险先暴露，利差率先走阔。",
            "line": "高利率持续 → 弱资质企业再融资成本飙升 → 信用利差走阔 → 银行惜贷 → 最终传导至股市盈利下修与裁员。",
            "capital_source": "企业债/高收益债基金（HYG/LQD）、险资信用配置盘、CLO 贷款抵押凭证与私募信贷（Private Credit）资金。",
            "operator": "信用债基金经理、投行信用交易与 CDS 做市台、不良资产/困境债对冲基金。",
            "playbook": "当企业现金流恶化或再融资墙临近，信用买方率先买入信用违约互换（CDS）保护或减持垃圾债换入国债，利差走阔直接推高企业发债门槛，提前触发衰退预警。",
            "today_analysis": (
                f"今日美国 10Y 无风险基准报 {_fmt(us10y, '%')}，2Y 报 {_fmt(us2y, '%')}，VIX 报 {_fmt(vix)}，"
                f"标普 500 报 {_fmt(sp500)}。高基准利率环境下，需格外留意企业再融资压力。"
            ),
            "watch_signal": "若股市小跌而 VIX 温和，多为正常回调；若 VIX 飙升伴随企业债信用利差急扩，才是系统性风险信号。",
            "related_metrics": ["us10y", "us2y", "vix", "usSP500"],
            "related_news": _pick_news(announcements, ["bank", "credit", "stability", "fed", "sec"]),
        },
        {
            "id": "liquidity_spiral_margin",
            "title": "流动性螺旋与追加保证金：为什么极端危机时连黄金也会短暂下跌？",
            "category": "市场定价与风险",
            "formula": "资产下跌 → 触发 Margin Call（追保）→ 被迫卖出流动性最好的资产 → 跨资产齐跌",
            "point": "在极端市场恐慌初期，加了杠杆的机构为了补足股票或期货保证金，不得不卖掉手里变现最快、仍有浮盈的资产（包括黄金和国债）来换取现金美元。",
            "line": "第一阶段“卖一切换现金”（黄金/美股/BTC 短暂同跌、DXY 急涨）→ 第二阶段央行出手救市或避险买盘回归 → 黄金与美债率先止跌反弹。",
            "capital_source": "对冲基金与期货账户的保证金杠杆池、券商/投行主经纪商（PB）融资额度以及交易所清算保证金。",
            "operator": "交易所清算所（CME/ICE）风控系统、投行 PB 追保部门以及被迫被动减仓的杠杆多资产基金。",
            "playbook": "当资产波动超出保证金覆盖，PB 与清算所发出日内追加保证金通知（Margin Call）；基金无法按时卖出缺乏流动性的资产，只能先抛售深度最好的黄金、美债、大盘股换取现金保命。",
            "today_analysis": (
                f"对照今日避险与风险资产快照：伦敦金 {_fmt(xau, ' 美元/盎司')}，COMEX 黄金 {_fmt(gc, ' 美元/盎司')}，"
                f"DXY {_fmt(dxy)}，VIX {_fmt(vix)}，比特币 {_fmt(btc, ' 美元')}。"
            ),
            "watch_signal": "区分“现金为王的流动性踩踏（金股同跌+DXY飙升）”与“普通避险（股跌金涨）”，避免在流动性冲击中误判逻辑。",
            "related_metrics": ["xau", "gc", "dxy", "vix", "btc"],
            "related_news": _pick_news(announcements, ["market", "fed", "stability", "cnbc", "global"]),
        },
        {
            "id": "bitcoin_macro_liquidity",
            "title": "比特币（BTC）的宏观属性：到底是“数字黄金”还是“高贝塔流动性晴雨表”？",
            "category": "市场定价与风险",
            "formula": "长期叙事 = 固定总量（2100万枚）抗法币贬值；短期定价 = 全球美元流动性 × 风险偏好",
            "point": "比特币供给上限固定、具备抗通胀叙事，但在机构化与现货 ETF 普及后，其日内与周度波动高度锚定全球美元流动性与纳斯达克科技股的风险偏好，呈现出 24/7 交易的高弹性特征。",
            "line": "全球流动性充裕 / 降息预期升温 → BTC 往往领先纳指走强；流动性收紧或 VIX 飙升 → BTC 因高杠杆与 24 小时连续交易常率先剧烈出清。",
            "capital_source": "美国现货比特币 ETF（IBIT 等）申赎资金、稳定币（USDT/USDC）离岸流动性、加密永续合约高杠杆资金与上市公司财资配置。",
            "operator": "传统资管 ETF 授权参与商（AP）、加密原生做市商（Wintermute 等）、CME 期货基差套利基金与全球 24/7 散户。",
            "playbook": "工作日跟随美股现货 ETF 净申赎与 CME 期货基差定价；周末休市期间传统市场关闭，BTC 成为唯一连续交易的宏观风险释放阀，永续合约高杠杆爆仓常放大短线振幅。",
            "today_analysis": (
                f"今日 BTC/USD（Kraken + CoinGecko 双源交叉验证）报 {_fmt(btc, ' 美元')}，"
                f"同期纳斯达克报 {_fmt(ixic)}，伦敦金报 {_fmt(xau, ' 美元/盎司')}，美国 10Y TIPS 报 {_fmt(tips10y, '%')}。"
            ),
            "watch_signal": "对比 BTC 与纳指、黄金的相关性切换：与黄金同涨偏“法币信用对冲”，与纳指同跌偏“流动性收紧”。",
            "related_metrics": ["btc", "usIXIC", "xau", "tips10y"],
            "related_news": _pick_news(announcements, ["sec", "fed", "market", "cnbc", "global"]),
        },

        # === 模块六：全球资金与操作主体 (31-40) ===
        {
            "id": "national_team_etf_stabilization",
            "title": "国家队与平准资金（中央汇金 / 互换便利）：护盘的钱从哪来、怎么操作？",
            "category": "全球资金与操作主体",
            "formula": "逆周期托底 = 长期稳定资金来源 × 宽基 ETF 集中申购/买入 → 阻断流动性负反馈",
            "point": "中国金融市场中的“国家队”以中央汇金为核心（并协同证金、险资长期试点及央行互换便利 SFISF 等工具），定位类似逆周期“类平准基金”，核心目标不是追涨短炒，而是在市场情绪极端承压或流动性失灵时稳定大盘预期。",
            "line": "市场出现非理性急跌或流动性收缩 → 国家队集中买入沪深300、上证50、中证500/1000 等宽基 ETF → 托住指数核心权重、阻断公募赎回与两融平仓的踩踏链条。",
            "capital_source": "中央汇金自有长期股权收益与发债融资、国有金融资本、以及中国人民银行创设的证券基金保险公司互换便利（SFISF）等流动性支持。",
            "operator": "中央汇金投资有限责任公司及委托的头部公募/券商执行席位（具体进出不预设公开点位，季报/中报披露持仓份额）。",
            "playbook": "偏好高流动性、低个股道德风险的头部宽基 ETF（如华泰柏瑞/易方达/嘉实沪深300ETF、华夏上证50ETF、南方中证500/1000ETF）；常在关键支撑位或尾盘通过大额买单托底，放量往往对应护盘或阶段性调仓窗口。",
            "today_analysis": (
                f"今日交易所直连监控：{etf_snapshot}。同期上证指数报 {_fmt(sh)}，沪深 300 报 {_fmt(hs300)}，"
                f"创业板指报 {_fmt(chinext)}，科创 50 报 {_fmt(star50)}。"
                f"将宽基 ETF 合计成交额与大盘日内波动结合观察，可直观辨别当前是存量自然博弈还是护盘资金显著放量。"
            ),
            "watch_signal": "盯紧页面「国家队宽基 ETF」模块：若单日 6 只 ETF 合计成交额较常态骤增数倍且伴随指数下影线拉起，往往是强信号。",
            "related_metrics": ["sh000001", "sh000300", "sz399006", "sh000688"],
            "related_news": _pick_news(announcements, ["人民银行", "金融稳定", "汇金", "资本市场", "pboc"]),
        },
        {
            "id": "sovereign_wealth_and_cb_reserves",
            "title": "主权财富基金与各国央行外储：贸易顺差和石油美元如何重塑黄金与美债？",
            "category": "全球资金与操作主体",
            "formula": "外汇盈余（资源/贸易顺差） → 央行外储（安全/流动） + 主权基金（跨代增值）",
            "point": "挪威主权基金（GPFG）、中东主权基金（ADIA/PIF）及各国央行外汇储备掌握着全球体量最大、久期最长的“超级主权钱”。它们没有短期赎回压力，其战略配置迁移直接决定美债与黄金的十年级大趋势。",
            "line": "地缘博弈与美债赤字上升 → 央行外储从单一美债向“黄金 + 非美资产”多元化迁移 → 为金价提供无视实际利率的刚性底部买盘，同时抬升长端美债期限溢价。",
            "capital_source": "石油/天然气出口财政盈余（中东、挪威）、长期经常账户贸易顺差积累的外汇储备（亚洲等新兴经济体）。",
            "operator": "各国央行外汇储备管理局（保守稳健，重流动性）与独立主权财富基金投资团队（配置全球股债、基建与 AI 股权）。",
            "playbook": "央行外储主要通过美联储托管账户买短/中期美债，并在伦敦场外现货市场分批增持实物黄金；主权基金则按全球市值权重做长期被动底仓，同时在一级/二级市场逆周期抄底核心战略资产。",
            "today_analysis": (
                f"对照主权资金最核心的两大锚：伦敦现货黄金报 {_fmt(xau, ' 美元/盎司')}，美国 10Y 国债收益率报 {_fmt(us10y, '%')}，"
                f"布伦特原油报 {_fmt(brent, ' 美元/桶')}，美元指数 DXY 报 {_fmt(dxy)}。"
                f"当油价坚挺或实际利率偏高（10Y TIPS {_fmt(tips10y, '%')}）而金价依然强势时，主权与央行买盘往往是背后的隐形推手。"
            ),
            "watch_signal": "定期跟踪 IMF COFER 全球外储货币占比、美国财政部 TIC 外国持美债月报以及世界黄金协会季度央行购金数据。",
            "related_metrics": ["xau", "us10y", "brent", "dxy"],
            "related_news": _pick_news(announcements, ["treasury", "gold", "oil", "global", "人民银行"]),
        },
        {
            "id": "primary_dealers_and_repo_plumbing",
            "title": "美联储一级交易商与商业银行债市盘：国债拍卖与 Repo 市场如何运转？",
            "category": "全球资金与操作主体",
            "formula": "国债发行/央行操作 → 一级交易商资产负债表（Repo 融资中介） → 全市场流动性",
            "point": "普通投资者并不直接和美联储或美国财政部做交易，真正处于全球美元心脏管道（Plumbing）中心的是 20 余家华尔街一级交易商（Primary Dealers）和大型商业银行司库，它们是美债拍卖的法定承销商与 Repo 回购市场的做市核心。",
            "line": "美债供给激增或季末监管考核（SLR）收紧 → 一级交易商资产负债表拥堵 → 回购利率（SOFR）跳升 → 全市场杠杆融资变贵、债市流动性瞬间变薄。",
            "capital_source": "商业银行存款、货币市场基金（MMF）隔夜回购出借资金、以及美联储常备回购便利（SRF）后备额度。",
            "operator": "摩根大通、高盛、美银、花旗等一级交易商固定收益自营/做市台，以及商业银行资产负债管理部（ALM）。",
            "playbook": "一级交易商必须参与每一场美债拍卖并兜底未认购份额，拿到债券后通过 Repo 市场向货基质押借入美元融资，再逐步分销给保险、养老金与对冲基金；一旦资产负债表满载，就会提高做市点差甚至引发债市剧烈波动。",
            "today_analysis": (
                f"今日全球债市核心定价锚：美国 10Y 收益率 {_fmt(us10y, '%')}，2Y 收益率 {_fmt(us2y, '%')}，"
                f"10Y–2Y 利差 {_fmt(t10y2y, '%')}，VIX {_fmt(vix)}。"
                f"银行与一级交易商的资产负债表松紧，决定了美债拍卖能否平稳消化以及风险资产的融资成本。"
            ),
            "watch_signal": "留意每季末/年末回购利率是否异动、美债拍卖尾部利差（Tail），以及美联储是否提及放宽 SLR 银行杠杆率监管。",
            "related_metrics": ["us10y", "us2y", "t10y2y", "vix"],
            "related_news": _pick_news(announcements, ["federal reserve", "treasury", "bank", "discount", "rate"]),
        },
        {
            "id": "passive_index_etf_giants",
            "title": "全球被动指数基金与 ETF 巨头：机械申赎为何造就“赢家通吃”与季调异动？",
            "category": "全球资金与操作主体",
            "formula": "新增定投/401(k) 流入 → 按市值权重无差别买入成分股 → 龙头市值越大、被动买盘越重",
            "point": "以先锋领航（Vanguard）、贝莱德（BlackRock）、道富（State Street）为代表的被动指数巨头已掌控美股半壁江山。被动资金不看估值高低、只按指数编制规则买卖，深刻改变了现代股市的定价弹性。",
            "line": "居民发薪日自动定投流入 ETF → 资金按市值比例持续买入头部科技权重 → 头部公司估值与权重自我强化；一旦指数季度调样或触发大规模净赎回，尾盘竞价会出现巨额机械买卖单。",
            "capital_source": "美国居民 401(k)/IRA 退休金自动扣款、全球个人与机构低费率 ETF 定投申购资金。",
            "operator": "大型被动资管指数复制团队、标普/MSCI/富时指数编制委员会，以及负责一二级市场套利的授权参与商（AP）。",
            "playbook": "只要有资金申购 SPY/VOO/QQQ，AP 就在二级市场按精确权重买齐一篮子成分股换取 ETF 份额，不判断贵贱；每逢 3/6/9/12 月指数再平衡生效日尾盘，被动基金必须在收盘竞价（MOC）完成调仓，常引发个股尾盘放量异动。",
            "today_analysis": (
                f"今日全球核心被动指数锚：标普 500 报 {_fmt(sp500)}，纳斯达克综合报 {_fmt(ixic)}，"
                f"沪深 300 报 {_fmt(hs300)}，恒生指数报 {_fmt(hsi)}。"
                f"美股与 A 股宽基 ETF 占比持续攀升，意味着指数权重结构本身已经成为核心定价变量。"
            ),
            "watch_signal": "重点留意每季 MSCI、标普 500 及沪深 300 样本股调整生效日尾盘，以及美股宽基 ETF 周度资金净流入/流出转向。",
            "related_metrics": ["usSP500", "usIXIC", "sh000300", "hkHSI"],
            "related_news": _pick_news(announcements, ["market", "sec", "economy", "cnbc", "global"]),
        },
        {
            "id": "global_macro_and_cta_funds",
            "title": "宏观对冲基金与 CTA 趋势资金：杠杆多资产交易为何在关键点位引发加速？",
            "category": "全球资金与操作主体",
            "formula": "价格突破关键均线/阈值 → CTA 趋势信号翻转 → 跨资产期货集中追买或止损",
            "point": "全球宏观对冲基金（偏主观基本面）与 CTA 基金（商品交易顾问，偏量化趋势跟踪）是最敏捷的“聪明钱”与“杠杆先锋”。它们能在几小时内同时在股指、国债、外汇、原油和黄金期货上切换多空方向。",
            "line": "宏观数据触发价格突破关键均线 → CTA 模型自动加仓顺势单 → 短期动量进一步自我强化；而当行情突然反转跌破止损带时，往往引发无差别的快速回撤。",
            "capital_source": "机构 LP（大学捐赠基金、养老金、家族办公室）出资 + 投行主经纪商（PB）提供的多倍保证金期货杠杆。",
            "operator": "桥水/都铎等宏观对冲基金经理，以及 AHL、Winton 等系统化 CTA 量化趋势模型团队。",
            "playbook": "主要使用流动性极佳的股指期货、美债期货、外汇远期和商品期货建仓（资本效率极高）；CTA 严格按价格动量（如 20/50/200 日趋势信号）和波动率倒数定仓位，不预测顶底，只在趋势确立后顺势推波助澜。",
            "today_analysis": (
                f"观察 CTA 最活跃的跨资产战场的今日快照：标普 500 {_fmt(sp500)}、美国 10Y {_fmt(us10y, '%')}、"
                f"美元指数 DXY {_fmt(dxy)}、WTI 原油 {_fmt(wti, ' 美元/桶')}、伦敦金 {_fmt(xau, ' 美元/盎司')}。"
                f"当多个市场同时出现单边急涨急跌而缺乏新消息时，往往是 CTA 触发了关键均线的机械调仓点位。"
            ),
            "watch_signal": "盯紧主要指数与美债收益率的 50 日/200 日关键技术位，以及 CFTC 每周持仓报告（COT）中投机净头寸拥挤度。",
            "related_metrics": ["usSP500", "us10y", "dxy", "wti", "xau"],
            "related_news": _pick_news(announcements, ["market", "oil", "fed", "cnbc", "global"]),
        },
        {
            "id": "multimanager_pod_and_risk_parity",
            "title": "多策略量化平台（Pod Shop）与风险平价：风控红线如何触发同步去杠杆？",
            "category": "全球资金与操作主体",
            "formula": "严格回撤止损（Pod） + 目标波动率定仓（风险平价） → 波动率飙升时强制齐砍仓位",
            "point": "华尔街近年最具统治力的两类机构模式：一是 Millennium/Citadel/Point72 等多策略平台（Pod Shop），把资金切给数百个独立团队并配以极高杠杆和严苛止损线；二是按波动率分配仓位的风险平价（Risk Parity）基金。",
            "line": "突发冲击导致相关性飙升或拥挤因子回撤 → 多个团队同时触及回撤红线（如 -3%/-5%）→ 平台风控强制削减总杠杆（Gross De-grossing）→ 引发跨行业、跨市场的拥挤踩踏。",
            "capital_source": "全球主权/养老金锁定期资金（常带多年赎回限制）叠加投行 PB 提供的 5–10 倍多空总杠杆额度。",
            "operator": "多策略平台中央风控委员会（CRO）与各细分行业 PM（Pod），以及风险平价自动再平衡系统。",
            "playbook": "平时维持市场中性（做多强势股、做空弱势股）或低波高杠杆套利（如美债现货/期货基差交易）；一旦市场剧烈震荡，中央风控立即强令“降总敞口”——同时卖出多头、买回空头，导致好股暴跌、垃圾股暴涨的“量化踩踏”异象。",
            "today_analysis": (
                f"今日系统性风控晴雨表：VIX 报 {_fmt(vix)}，纳斯达克报 {_fmt(ixic)}，"
                f"美国 10Y 收益率 {_fmt(us10y, '%')}，比特币报 {_fmt(btc, ' 美元')}。"
                f"当 VIX 从低位突然跳升且股债同跌时，高杠杆 Pod 与风险平价资金往往是最先被动减仓的边际卖盘。"
            ),
            "watch_signal": "观察高动量拥挤股与弱势空头股是否出现剧烈反向剧震（Factor Rotation），这是多策略平台集体降杠杆的典型指纹。",
            "related_metrics": ["vix", "usIXIC", "us10y", "btc"],
            "related_news": _pick_news(announcements, ["market", "stability", "fed", "sec", "cnbc"]),
        },
        {
            "id": "options_market_makers_gamma",
            "title": "期权做市商与 Gamma 挤压（0DTE）：做市商对冲为何会在盘中“助涨杀跌”？",
            "category": "全球资金与操作主体",
            "formula": "正 Gamma（做市商高抛低吸压波动） vs 负 Gamma（做市商追涨杀跌放大波动）",
            "point": "随着美股末日期权（0DTE，当日到期期权）成交占比突破半数，期权市场已从“附属品”变成牵动大盘日内走势的引擎。期权做市商不赌方向，只赚买卖价差，但为了保持 Delta 中性，他们必须随股价波动不断在现货/期货市场反向或同向对冲。",
            "line": "当市场处于负 Gamma 区间（做市商净卖出看跌或看涨期权）→ 股市下跌时做市商被迫加速卖出股指期货对冲、股市上涨时被迫加速追买 → 日内波动被机械性放大（Gamma Squeeze）。",
            "capital_source": "顶尖高频做市商自有净资本、清算会员信用额度及证券借贷融资池。",
            "operator": "Citadel Securities、Jane Street、Optiver、Susquehanna（SIG）等全球期权做市巨头的高频对冲引擎。",
            "playbook": "散户与机构买入大量 0DTE 看涨/看跌期权时，做市商作为对手方接单，并按实时 Delta/Gamma 变化在标普期货（ES）与个股现货中毫秒级动态对冲；大额期权到期行权价附近常形成“磁吸钉住效应（Pinning）”。",
            "today_analysis": (
                f"今日美股波动与期权定价窗口：标普 500 报 {_fmt(sp500)}，纳斯达克报 {_fmt(ixic)}，"
                f"VIX 波动率指数报 {_fmt(vix)}。"
                f"当 VIX 处于低位（正 Gamma 居多）时大盘往往窄幅磨蹭；一旦跌破关键期权集中行权价进入负 Gamma 区，尾盘常出现急加速。"
            ),
            "watch_signal": "留意每逢月度期权到期日（OPEX）及季度“四巫日”前后的盘中振幅放大与尾盘反转现象。",
            "related_metrics": ["usSP500", "usIXIC", "vix"],
            "related_news": _pick_news(announcements, ["market", "sec", "cnbc", "economy"]),
        },
        {
            "id": "global_insurers_and_pensions",
            "title": "全球险资与养老金（长钱负债驱动）：保费与退休金为何偏爱超长债与高股息？",
            "category": "全球资金与操作主体",
            "formula": "资产久期 ≈ 负债久期（LDI 负债驱动投资） + 稳定现金流覆盖保单预定利率",
            "point": "保险公司与养老金手握长达 10–30 年的长期负债（未来要赔付的保单和养老金），它们最怕的不是短期波动，而是“资产收益率跑不赢承诺给客户的刚性负债成本”（利差损）。",
            "line": "国内无风险利率下行 → 固收资产票息不足以覆盖保单成本 → 险资拉长国债久期并系统性增配高股息红利股（银行/公用事业/能源）；欧美养老金则在利率上行后增配长债锁定收益并季末再平衡股债比例。",
            "capital_source": "居民持续缴纳的寿险/年金保费、企业年金与主权养老保险（如社保基金、CalPERS、日本 GPIF）。",
            "operator": "大型保险资管投资决策委员会（如平安/国寿资管）、全球养老金理事会及其委外管理人。",
            "playbook": "以“配置盘”为主、极少追涨杀跌：债市逢收益率冲高就买入 10Y–30Y 超长国债锁息；权益端在新会计准则（IFRS9）下偏好计入 FVOCI 的高股息蓝筹（靠分红入利润表、免受股价波动冲击）。",
            "today_analysis": (
                f"对照中美长钱定价锚：中国 5Y LPR {_fmt(lpr5, '%')}、沪深 300 {_fmt(hs300)}、恒生指数 {_fmt(hsi)}；"
                f"美国 10Y 国债收益率 {_fmt(us10y, '%')}、标普 500 {_fmt(sp500)}。"
                f"国内低利率与海外高利率的差异，决定了中国险资积极抢筹高股息资产，而欧美养老金则能用高息长债轻松满足精算回报目标。"
            ),
            "watch_signal": "关注金融监管总局对险资权益投资比例/长周期考核的政策变化，以及季末全球养老金股债再平衡方向。",
            "related_metrics": ["cn_lpr_lpr5y", "sh000300", "us10y", "usSP500"],
            "related_news": _pick_news(announcements, ["人民银行", "金融稳定", "利率", "treasury", "economy"]),
        },
        {
            "id": "mutual_funds_margin_and_hot_money",
            "title": "公募基金、两融杠杆与活跃游资：散户主导市场的申赎循环与题材博弈",
            "category": "全球资金与操作主体",
            "formula": "赚钱效应 → 基民申购 / 两融加杠杆 / 游资接力（正反馈）；回撤 → 赎回潮被迫砍仓（负反馈）",
            "point": "与美股以养老金、被动 ETF 和公司回购为主不同，A 股及部分亚洲新兴市场的边际定价深受“主动公募申赎周期 + 券商两融杠杆 + 短线活跃游资”三股力量交织影响，因此换手率高、板块轮动与情绪弹性极大。",
            "line": "风险偏好回升 → 游资与两融率先点火科技/中小盘题材（创业板/科创50领涨）→ 业绩跑出后吸引基民申购公募 → 抱团加速；反之市场走弱时，公募为应对赎回不得不卖出流动性最好的重仓股。",
            "capital_source": "居民银行存款搬家（公募申购）、高净值个人与券商融资融券授信（两融杠杆）、短线游资自有资金及量化私募指增资金。",
            "operator": "主动权益公募基金经理（受相对排名与申赎约束）、券商营业部大户/游资席位，以及 A 股量化私募算法。",
            "playbook": "公募在业绩排名驱动下容易形成景气赛道抱团，面对大额赎回只能被动降仓；游资专注涨停板情绪接力与政策题材博弈；量化私募则在中小盘高换手区间通过 T+0 统计套利提供并消耗日内流动性。",
            "today_analysis": (
                f"今日 A 股高弹性与大盘对照：创业板指报 {_fmt(chinext)}，科创 50 报 {_fmt(star50)}，"
                f"上证指数报 {_fmt(sh)}；同日国家队风向标方面，{etf_snapshot}。"
                f"对比“双创（成长/游资/两融活跃区）”与“宽基 ETF（机构/国家队主阵地）”的强弱，可迅速判断当下是谁在掌握盘面定价权。"
            ),
            "watch_signal": "重点跟踪 A 股全市场成交额能否维持活跃、融资余额净增减，以及创业板/科创 50 与上证 50/沪深 300 的风格剪刀差。",
            "related_metrics": ["sz399006", "sh000688", "sh000001", "sh000300"],
            "related_news": _pick_news(announcements, ["人民银行", "统计局", "金融稳定", "资本市场", "经济"]),
        },
        {
            "id": "corporate_buybacks_and_hedgers",
            "title": "上市公司回购与大宗产业套保盘：美股最大持续买盘与商品期货的真实对手方",
            "category": "全球资金与操作主体",
            "formula": "股票回购 = 减少流通股本、直接抬升 EPS；产业套保 = 锁定利润、在期货端提供天然逆向筹码",
            "point": "除了金融买方，实体企业本身就是市场里不容忽视的巨型操作人：在美股，科技巨头等上市公司的股票回购（Buyback）常年是股市最大的单一净买盘；在大宗商品市场，油企、矿企与航司的套期保值盘则是投机资金最真实的对手方。",
            "line": "美股财报季前 4–5 周进入回购静默期（Blackout Window）→ 最大稳定买盘暂时缺席、波动易放大 → 财报落地后回购重启托底；商品急涨时矿企/油企在远期期货大举卖出套保，往往压制远月涨幅。",
            "capital_source": "上市公司巨额自由现金流（或低息发债融资），以及实体矿企、油企、冶炼厂与航空公司的经营现金流与授信保证金。",
            "operator": "上市公司 CFO/财资部（委托投行按 SEC 10b-18 规则执行回购）、实体产业企业风险管理与套保交易台。",
            "playbook": "回购执行台按 VWAP（成交量加权均价）每日稳定买入自家股票、逢回调加大买入力度；产业套保台则反向操作——油价/铜价暴涨超过成本线时在期货端做空锁利，跌破行业成本线时减少套保甚至锁价囤货。",
            "today_analysis": (
                f"今日权益回购核心锚与大宗套保战场：标普 500 报 {_fmt(sp500)}，纳斯达克报 {_fmt(ixic)}；"
                f"大宗端 WTI 原油报 {_fmt(wti, ' 美元/桶')}，COMEX 铜报 {_fmt(copper, ' 美分/磅')}，COMEX 期金报 {_fmt(gc, ' 美元/盎司')}。"
                f"理解产业资本的“逆向套保”与龙头的“回购节奏”，才能看懂许多看似违背情绪的筑底与滞涨。"
            ),
            "watch_signal": "留意每季度美股财报季前后的“回购静默期窗口”，以及原油/铜价触及行业边际成本线时的期货远近月结构变化。",
            "related_metrics": ["usSP500", "usIXIC", "wti", "copper", "gc"],
            "related_news": _pick_news(announcements, ["oil", "energy", "trade", "sec", "cnbc"]),
        },
    ]

    idx = today.toordinal() % len(catalog)
    return {
        "today_index": idx,
        "date": today.isoformat(),
        "total_lessons": len(catalog),
        "today": catalog[idx],
        "catalog": catalog,
    }
