#!/usr/bin/env python3
"""
Daily Monetary & Financial Economics Lesson Generator (30-Lesson Monthly Curriculum).
100% grounded in today's verified hard metrics and official announcements — zero hallucinated numbers.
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


def build_lessons(metrics: list[dict[str, Any]], announcements: list[dict[str, Any]], today: dt.date) -> dict[str, Any]:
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
    hsi = _m(mm, "hkHSI")
    hstech = _m(mm, "hkHSTECH")
    sp500 = _m(mm, "usSP500")
    ixic = _m(mm, "usIXIC")

    catalog: list[dict[str, Any]] = [
        # === 模块一：利率、债券与美联储 (1-8) ===
        {
            "id": "real_yield_and_gold",
            "title": "实际利率（TIPS）与黄金定价：为什么金价最怕“实际利率上行”？",
            "category": "利率与美联储",
            "formula": "名义利率 ≈ 实际利率（TIPS） + 盈亏平衡通胀预期（Breakeven）",
            "point": "实际利率是扣除通胀预期后的真实资金回报率（市场常用美国 10 年期 TIPS 收益率衡量）。黄金本身不产生利息，持有黄金的“机会成本”就是无风险实际利率。",
            "line": "实际利率上升 → 持有生息美债的真实回报变高 → 无息资产黄金承压；反之实际利率下行或降息预期升温 → 黄金估值抬升。但若避险情绪或央行购金占主导，金价也可能与实际利率短期脱钩。",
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
            "today_analysis": (
                f"今日 BTC/USD（Kraken + CoinGecko 双源交叉验证）报 {_fmt(btc, ' 美元')}，"
                f"同期纳斯达克报 {_fmt(ixic)}，伦敦金报 {_fmt(xau, ' 美元/盎司')}，美国 10Y TIPS 报 {_fmt(tips10y, '%')}。"
            ),
            "watch_signal": "对比 BTC 与纳指、黄金的相关性切换：与黄金同涨偏“法币信用对冲”，与纳指同跌偏“流动性收紧”。",
            "related_metrics": ["btc", "usIXIC", "xau", "tips10y"],
            "related_news": _pick_news(announcements, ["sec", "fed", "market", "cnbc", "global"]),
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
