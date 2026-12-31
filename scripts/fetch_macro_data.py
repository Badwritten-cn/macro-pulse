#!/usr/bin/env python3
"""
Macro Pulse — Hard-Data Fetcher & Cross-Validator
Zero third-party dependencies (Python 3 stdlib + curl).
Fetches authoritative financial & macro indicators, cross-checks independent sources,
assigns verification tiers, and outputs static JSON for GitHub Pages.
"""

from __future__ import annotations

import calendar
import datetime as dt
import json
import os
import ssl
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from daily_lesson import build_lessons
from fetch_news import fetch_all_announcements

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
HISTORY_DIR = DATA_DIR / "history"

BJT = dt.timezone(dt.timedelta(hours=8))
SSL_CTX = ssl.create_default_context()


def now_bjt() -> dt.datetime:
    return dt.datetime.now(BJT)


def http_get(url: str, headers: dict[str, str] | None = None, timeout: int = 12) -> tuple[int, bytes, str]:
    """Fetch URL with urllib first, falling back to curl if urllib times out or fails."""
    hdrs = {"User-Agent": "Mozilla/5.0 (compatible; MacroPulseBot/1.0)"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
            return resp.status, resp.read(), ""
    except Exception as e:
        # Fallback to curl (handles macOS proxy / HTTP2 / TLS edge cases cleanly)
        cmd = ["curl", "-sS", "-L", "--max-time", str(timeout), "-w", "\n%{http_code}"]
        for k, v in hdrs.items():
            cmd.extend(["-H", f"{k}: {v}"])
        cmd.append(url)
        try:
            proc = subprocess.run(cmd, capture_output=True, timeout=timeout + 3)
            if proc.returncode == 0 and b"\n" in proc.stdout:
                body, code_bytes = proc.stdout.rsplit(b"\n", 1)
                code = int(code_bytes.decode("ascii", "ignore").strip() or "0")
                return code, body, ""
            return 0, b"", f"urllib={e}; curl_rc={proc.returncode}"
        except Exception as ce:
            return 0, b"", f"urllib={e}; curl={ce}"


def fetch_fred_series(series_id: str) -> dict[str, Any]:
    """Fetch a FRED series CSV via curl (official Federal Reserve Bank of St. Louis)."""
    since = f"{dt.date.today().year - 1}-12-10"
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}&cosd={since}"
    source_page = f"https://fred.stlouisfed.org/series/{series_id}"
    cmd = ["curl", "-sS", "-L", "--max-time", "15", url]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=18)
        if proc.returncode != 0:
            return {"ok": False, "error": f"curl rc={proc.returncode}", "source_url": source_page}
        rows: list[tuple[str, float]] = []
        for line in proc.stdout.splitlines()[1:]:
            if "," not in line:
                continue
            d_str, v_str = line.split(",", 1)
            v_str = v_str.strip()
            if not v_str or v_str == ".":
                continue
            try:
                rows.append((d_str.strip(), float(v_str)))
            except ValueError:
                continue
        if not rows:
            return {"ok": False, "error": "empty series", "source_url": source_page}
        latest_date, latest_val = rows[-1]
        prev_val = rows[-2][1] if len(rows) >= 2 else None
        change = round(latest_val - prev_val, 4) if prev_val is not None else None
        pct = round((latest_val - prev_val) / abs(prev_val) * 100, 2) if (prev_val is not None and prev_val != 0) else None
        spark = [r[1] for r in rows[-20:]]
        return {
            "ok": True,
            "value": latest_val,
            "prev": prev_val,
            "change": change,
            "pct": pct,
            "as_of": latest_date,
            "sparkline": spark,
            "history_rows": rows,
            "source_name": "FRED (美联储圣路易斯分行)",
            "source_url": source_page,
            "is_official": True,
        }
    except Exception as e:
        return {"ok": False, "error": str(e), "source_url": source_page}


def fetch_tencent_quotes() -> dict[str, dict[str, Any]]:
    """Fetch A-share, HK, US indices, and National Team broad-based ETFs from Tencent Finance."""
    codes = [
        "sh000001", "sz399001", "sh000300", "sz399006", "sh000688",
        "hkHSI", "hkHSTECH", "usINX", "usIXIC",
        "sh510300", "sh510310", "sz159919", "sh510050", "sh510500", "sh512100",
    ]
    url = f"https://qt.gtimg.cn/q={','.join(codes)}"
    status, body, err = http_get(url)
    out: dict[str, dict[str, Any]] = {}
    if status != 200:
        return {"_error": {"ok": False, "error": err or f"HTTP {status}"}}
    text = body.decode("gbk", "ignore")
    for line in text.splitlines():
        if '="' not in line:
            continue
        left, right = line.split('="', 1)
        code = left.replace("v_", "").strip()
        parts = right.rstrip('";').split("~")
        if len(parts) < 38:
            continue
        try:
            price = float(parts[3])
            prev_close = float(parts[4]) if parts[4] else None
            change = float(parts[31]) if parts[31] else (round(price - prev_close, 4) if prev_close else None)
            pct = float(parts[32]) if parts[32] else None
            amount_wan = float(parts[37]) if parts[37] else 0.0
            raw_time = parts[30].strip()
            if len(raw_time) == 14 and raw_time.isdigit():
                as_of = f"{raw_time[0:4]}-{raw_time[4:6]}-{raw_time[6:8]} {raw_time[8:10]}:{raw_time[10:12]}"
            else:
                as_of = raw_time.replace("/", "-")
            out[code] = {
                "ok": True,
                "name": parts[1],
                "value": price,
                "prev": prev_close,
                "change": change,
                "pct": pct,
                "amount_yi": round(amount_wan / 10000.0, 2),
                "as_of": as_of,
                "source_name": "腾讯财经行情",
                "source_url": f"https://gu.qq.com/{code}",
                "is_official": False,
            }
        except ValueError:
            continue
    return out


def fetch_sina_quotes() -> dict[str, dict[str, Any]]:
    """Fetch global commodities, FX, gold, US, A-share, and HK indices from Sina Finance."""
    codes = [
        "hf_XAU", "hf_GC", "hf_CL", "hf_OIL", "hf_HG",
        "fx_susdcnh", "DINIW", "gb_inx", "gb_ixic",
        "sh000001", "sz399001", "sh000300", "sz399006", "sh000688", "rt_hkHSI",
    ]
    url = f"https://hq.sinajs.cn/list={','.join(codes)}"
    status, body, err = http_get(url, headers={"Referer": "https://finance.sina.com.cn/"})
    out: dict[str, dict[str, Any]] = {}
    if status != 200:
        return {"_error": {"ok": False, "error": err or f"HTTP {status}"}}
    text = body.decode("gbk", "ignore")
    for line in text.splitlines():
        if '="' not in line:
            continue
        left, right = line.split('="', 1)
        code = left.replace("var hq_str_", "").strip()
        vals = right.rstrip('";').split(",")
        if not vals or not vals[0]:
            continue
        try:
            if code.startswith("hf_"):
                # [0]=price, [6]=time, [7]=prev_settle, [12]=date
                price = float(vals[0])
                prev = float(vals[7]) if len(vals) > 7 and vals[7] else None
                change = round(price - prev, 4) if prev else None
                pct = round((price - prev) / prev * 100, 2) if (prev and prev != 0) else None
                date_str = vals[12] if len(vals) > 12 else ""
                time_str = vals[6] if len(vals) > 6 else ""
                as_of = f"{date_str} {time_str}".strip()
                sym = code.replace("hf_", "")
                out[code] = {
                    "ok": True,
                    "value": price,
                    "prev": prev,
                    "change": change,
                    "pct": pct,
                    "as_of": as_of,
                    "source_name": "新浪财经外盘",
                    "source_url": f"https://finance.sina.com.cn/futures/quotes/{sym}.shtml",
                    "is_official": False,
                }
            elif code in ("fx_susdcnh", "DINIW"):
                # [0]=time, [1]=price, [3]=prev_close, [10 or 17]=date
                price = float(vals[1])
                prev = float(vals[3]) if len(vals) > 3 and vals[3] else None
                change = round(price - prev, 4) if prev else None
                pct = round((price - prev) / prev * 100, 2) if (prev and prev != 0) else None
                date_str = next((v for v in reversed(vals) if len(v) == 10 and v.count("-") == 2), "")
                as_of = f"{date_str} {vals[0]}".strip()
                out[code] = {
                    "ok": True,
                    "value": price,
                    "prev": prev,
                    "change": change,
                    "pct": pct,
                    "as_of": as_of,
                    "source_name": "新浪外汇行情",
                    "source_url": "https://finance.sina.com.cn/forex/",
                    "is_official": False,
                }
            elif code.startswith("gb_"):
                # [0]=name, [1]=price, [2]=pct, [3]=datetime, [4]=change
                price = float(vals[1])
                pct = float(vals[2])
                change = float(vals[4]) if len(vals) > 4 and vals[4] else None
                as_of = vals[3] if len(vals) > 3 else ""
                out[code] = {
                    "ok": True,
                    "value": price,
                    "change": change,
                    "pct": pct,
                    "as_of": as_of,
                    "source_name": "新浪美股行情",
                    "source_url": "https://finance.sina.com.cn/stock/usstock/",
                    "is_official": False,
                }
            elif code in ("sh000001", "sz399001", "sh000300", "sz399006", "sh000688"):
                # [0]=name, [1]=open, [2]=prev_close, [3]=price, ..., [30]=date, [31]=time
                price = float(vals[3])
                prev = float(vals[2]) if len(vals) > 2 and vals[2] else None
                change = round(price - prev, 2) if prev else None
                pct = round((price - prev) / prev * 100, 2) if (prev and prev != 0) else None
                as_of = f"{vals[30]} {vals[31]}".strip() if len(vals) > 31 else ""
                out[code] = {
                    "ok": True,
                    "value": price,
                    "prev": prev,
                    "change": change,
                    "pct": pct,
                    "as_of": as_of,
                    "source_name": "新浪 A 股行情",
                    "source_url": f"https://finance.sina.com.cn/realstock/company/{code}/nc.shtml",
                    "is_official": False,
                }
            elif code == "rt_hkHSI":
                # [0]=en_name, [1]=cn_name, [2]=open, [3]=prev_close, ..., [6]=price, [7]=change, [8]=pct, [17]=date, [18]=time
                price = float(vals[6])
                prev = float(vals[3]) if len(vals) > 3 and vals[3] else None
                change = float(vals[7]) if len(vals) > 7 and vals[7] else None
                pct = float(vals[8]) if len(vals) > 8 and vals[8] else None
                as_of = f"{vals[17].replace('/', '-')} {vals[18]}".strip() if len(vals) > 18 else ""
                out[code] = {
                    "ok": True,
                    "value": price,
                    "prev": prev,
                    "change": change,
                    "pct": pct,
                    "as_of": as_of,
                    "source_name": "新浪港股行情",
                    "source_url": "https://stock.finance.sina.com.cn/hkstock/quotes/HSI.html",
                    "is_official": False,
                }
        except (ValueError, IndexError):
            continue
    return out


def fetch_eastmoney_macro() -> dict[str, dict[str, Any]]:
    """Fetch China official macro data mirrored by Eastmoney Data Center (NBS / PBOC)."""
    specs = [
        ("cpi", "RPT_ECONOMY_CPI", "REPORT_DATE"),
        ("pmi", "RPT_ECONOMY_PMI", "REPORT_DATE"),
        ("lpr", "RPTA_WEB_RATE", "TRADE_DATE"),
        ("m2", "RPT_ECONOMY_CURRENCY_SUPPLY", "REPORT_DATE"),
        ("gdp", "RPT_ECONOMY_GDP", "REPORT_DATE"),
    ]
    out: dict[str, dict[str, Any]] = {}
    for key, rpt, sort_col in specs:
        page_size = 24 if key == "lpr" else 12
        url = (
            f"https://datacenter-web.eastmoney.com/api/data/v1/get?"
            f"reportName={rpt}&columns=ALL&pageSize={page_size}&sortColumns={sort_col}&sortTypes=-1"
        )
        status, body, err = http_get(url)
        if status != 200:
            out[key] = {"ok": False, "error": err or f"HTTP {status}"}
            continue
        try:
            j = json.loads(body.decode("utf-8", "ignore"))
            rows = (j.get("result") or {}).get("data") or []
            if not rows:
                out[key] = {"ok": False, "error": "no rows"}
                continue
            out[key] = {"ok": True, "rows": rows}
        except Exception as e:
            out[key] = {"ok": False, "error": str(e)}
    return out


def fetch_crypto() -> dict[str, dict[str, Any]]:
    """Fetch BTC/USD from two independent exchanges/aggregators: Kraken & CoinGecko."""
    out: dict[str, dict[str, Any]] = {}

    # 1. Kraken
    st, body, err = http_get("https://api.kraken.com/0/public/Ticker?pair=XBTUSD")
    if st == 200:
        try:
            j = json.loads(body.decode("utf-8", "ignore"))
            tk = (j.get("result") or {}).get("XXBTZUSD") or {}
            price = float(tk["c"][0])
            open_p = float(tk["o"])
            change = round(price - open_p, 2)
            pct = round((price - open_p) / open_p * 100, 2) if open_p else None
            out["kraken"] = {
                "ok": True,
                "value": price,
                "change": change,
                "pct": pct,
                "as_of": now_bjt().strftime("%Y-%m-%d %H:%M"),
                "source_name": "Kraken 现货交易所",
                "source_url": "https://www.kraken.com/prices/bitcoin",
                "is_official": False,
            }
        except Exception as e:
            out["kraken"] = {"ok": False, "error": str(e)}
    else:
        out["kraken"] = {"ok": False, "error": err or f"HTTP {st}"}

    # 2. CoinGecko
    st, body, err = http_get(
        "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_24hr_change=true"
    )
    if st == 200:
        try:
            j = json.loads(body.decode("utf-8", "ignore"))
            btc = j.get("bitcoin") or {}
            price = float(btc["usd"])
            pct = round(float(btc.get("usd_24hr_change", 0.0)), 2)
            out["coingecko"] = {
                "ok": True,
                "value": price,
                "change": None,
                "pct": pct,
                "as_of": now_bjt().strftime("%Y-%m-%d %H:%M"),
                "source_name": "CoinGecko 聚合行情",
                "source_url": "https://www.coingecko.com/en/coins/bitcoin",
                "is_official": False,
            }
        except Exception as e:
            out["coingecko"] = {"ok": False, "error": str(e)}
    else:
        out["coingecko"] = {"ok": False, "error": err or f"HTTP {st}"}

    return out


def fetch_tencent_kline(code: str, qfq: bool = False) -> list[tuple[str, float]]:
    """Fetch daily closing kline history from Tencent Finance for YTD & 20-day sparkline."""
    adj = "qfq" if qfq else ""
    url = f"https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param={code},day,,,300,{adj}"
    st, body, _ = http_get(url, timeout=12)
    if st != 200:
        return []
    try:
        j = json.loads(body.decode("utf-8", "ignore"))
        d = (j.get("data") or {}).get(code) or {}
        raw_rows = d.get("qfqday") if qfq else (d.get("day") or d.get("qfqday"))
        rows: list[tuple[str, float]] = []
        for r in raw_rows or []:
            if len(r) >= 3 and r[0] and r[2]:
                rows.append((str(r[0])[:10], float(r[2])))
        return rows
    except Exception:
        return []


def fetch_sina_futures_kline(symbol: str) -> list[tuple[str, float]]:
    """Fetch daily closing history for global futures/spot (e.g. XAU) from Sina Finance."""
    url = f"https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var/GlobalFuturesService.getGlobalFuturesDailyKLine?symbol={symbol}"
    st, body, _ = http_get(url, headers={"Referer": "https://finance.sina.com.cn/"}, timeout=15)
    if st != 200:
        return []
    try:
        txt = body.decode("utf-8", "ignore")
        s_idx = txt.find("[")
        e_idx = txt.rfind("]")
        if s_idx == -1 or e_idx == -1:
            return []
        arr = json.loads(txt[s_idx : e_idx + 1])
        rows: list[tuple[str, float]] = []
        for r in arr[-400:]:
            d_str = str(r.get("date") or "")[:10]
            c_val = r.get("close")
            if d_str and c_val not in (None, ""):
                rows.append((d_str, float(c_val)))
        return rows
    except Exception:
        return []


def fetch_sina_forex_kline(symbol: str) -> list[tuple[str, float]]:
    """Fetch daily closing history for FX (e.g. fx_susdcnh) from Sina Finance."""
    url = f"https://vip.stock.finance.sina.com.cn/forex/api/jsonp.php/var/NewForexService.getDayKLine?symbol={symbol}"
    st, body, _ = http_get(url, headers={"Referer": "https://finance.sina.com.cn/"}, timeout=15)
    if st != 200:
        return []
    try:
        txt = body.decode("utf-8", "ignore")
        q1 = txt.find('"')
        q2 = txt.rfind('"')
        if q1 == -1 or q2 <= q1:
            return []
        payload = txt[q1 + 1 : q2]
        rows: list[tuple[str, float]] = []
        for item in payload.split("|")[-400:]:
            parts = [p.strip() for p in item.split(",") if p.strip()]
            # format: date,open,low,high,close
            if len(parts) >= 5 and len(parts[0]) == 10:
                rows.append((parts[0], float(parts[4])))
        return rows
    except Exception:
        return []


def fetch_yahoo_kline(symbol: str, scale: float = 1.0) -> list[tuple[str, float]]:
    """Fetch daily closing history from Yahoo Finance chart API."""
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=2y&interval=1d"
    st, body, _ = http_get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=12)
    if st != 200:
        return []
    try:
        j = json.loads(body.decode("utf-8", "ignore"))
        res = (j.get("chart") or {}).get("result") or []
        if not res:
            return []
        ts_list = res[0].get("timestamp") or []
        closes = ((res[0].get("indicators") or {}).get("quote") or [{}])[0].get("close") or []
        rows: list[tuple[str, float]] = []
        for ts, c in zip(ts_list, closes):
            if c is None:
                continue
            d_str = dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%d")
            rows.append((d_str, round(float(c) * scale, 6)))
        return rows
    except Exception:
        return []


def fetch_kraken_daily_ohlc() -> list[tuple[str, float]]:
    """Fetch daily BTC/USD closing history from Kraken exchange."""
    since_ts = int(dt.datetime(dt.date.today().year - 1, 12, 10, tzinfo=dt.timezone.utc).timestamp())
    url = f"https://api.kraken.com/0/public/OHLC?pair=XBTUSD&interval=1440&since={since_ts}"
    st, body, _ = http_get(url, timeout=12)
    if st != 200:
        return []
    try:
        j = json.loads(body.decode("utf-8", "ignore"))
        raw = (j.get("result") or {}).get("XXBTZUSD") or []
        rows: list[tuple[str, float]] = []
        for r in raw:
            d_str = dt.datetime.fromtimestamp(int(r[0]), dt.timezone.utc).strftime("%Y-%m-%d")
            rows.append((d_str, float(r[4])))
        return rows
    except Exception:
        return []


def compute_ytd(
    current_val: float | None,
    as_of: str | None,
    rows: list[tuple[str, float]],
    mode: str = "pct",
) -> dict[str, Any]:
    """Compute YTD change (% or bp) using the last trading day close of (ref_year - 1)."""
    if current_val is None or not rows:
        return {}
    ref_year = None
    if as_of and len(as_of) >= 4 and as_of[:4].isdigit():
        ref_year = int(as_of[:4])
    if ref_year is None:
        ref_year = int(rows[-1][0][:4])
    prev_year = ref_year - 1
    prev_prefix = f"{prev_year}-"
    prev_rows = [r for r in rows if r[0].startswith(prev_prefix)]
    if not prev_rows:
        return {}
    base_date, base_val = prev_rows[-1]
    if base_val == 0:
        return {}
    out: dict[str, Any] = {
        "ytd_year": ref_year,
        "ytd_base_date": base_date,
        "ytd_base_value": round(base_val, 4),
    }
    if mode == "bp":
        out["ytd_bp"] = int(round((float(current_val) - base_val) * 100.0))
    else:
        out["ytd_pct"] = round((float(current_val) - base_val) / abs(base_val) * 100.0, 2)
    return out


def build_metric(
    metric_id: str,
    name: str,
    category: str,
    unit: str,
    decimals: int,
    primary: dict[str, Any] | None,
    secondary: dict[str, Any] | None = None,
    tolerance_pct: float = 1.0,
    note: str = "",
) -> dict[str, Any]:
    """Assemble a verified metric card with explicit tier & cross-check metadata."""
    p_ok = bool(primary and primary.get("ok"))
    s_ok = bool(secondary and secondary.get("ok"))

    if not p_ok and not s_ok:
        err = (primary or {}).get("error") or (secondary or {}).get("error") or "数据源无响应"
        return {
            "id": metric_id,
            "name": name,
            "category": category,
            "unit": unit,
            "decimals": decimals,
            "value": None,
            "change": None,
            "pct": None,
            "as_of": None,
            "tier": "unavailable",
            "tier_label": "暂缺",
            "sources": [],
            "cross_check": {"status": "unavailable", "detail": err},
            "note": note,
        }

    chosen = primary if p_ok else secondary
    assert chosen is not None
    sources = [
        {
            "name": chosen["source_name"],
            "url": chosen["source_url"],
            "value": chosen["value"],
            "as_of": chosen.get("as_of"),
        }
    ]

    tier = "official" if chosen.get("is_official") else "single_source"
    tier_label = "官方一手" if tier == "official" else "单源待核实"
    cross_check: dict[str, Any] = {"status": tier, "detail": "单一来源" if tier == "single_source" else "官方直连数据源"}

    if p_ok and s_ok:
        assert primary is not None and secondary is not None
        sources.append(
            {
                "name": secondary["source_name"],
                "url": secondary["source_url"],
                "value": secondary["value"],
                "as_of": secondary.get("as_of"),
            }
        )
        v1, v2 = float(primary["value"]), float(secondary["value"])
        diff_pct = abs(v1 - v2) / max(abs(v1), 1e-9) * 100.0
        if diff_pct <= tolerance_pct:
            tier = "official" if primary.get("is_official") else "cross_checked"
            tier_label = "官方+交叉验证" if primary.get("is_official") else "多源一致"
            cross_check = {
                "status": "matched",
                "diff_pct": round(diff_pct, 3),
                "tolerance_pct": tolerance_pct,
                "detail": f"双源偏差 {diff_pct:.2f}%（阈值 ≤ {tolerance_pct}%）",
            }
        else:
            tier = "conflict"
            tier_label = "数据冲突"
            cross_check = {
                "status": "conflict",
                "diff_pct": round(diff_pct, 3),
                "tolerance_pct": tolerance_pct,
                "detail": f"双源偏差 {diff_pct:.2f}% 超出阈值 {tolerance_pct}%（可能因收盘/结算时点不同）",
            }

    return {
        "id": metric_id,
        "name": name,
        "category": category,
        "unit": unit,
        "decimals": decimals,
        "value": chosen["value"],
        "change": chosen.get("change"),
        "pct": chosen.get("pct"),
        "as_of": chosen.get("as_of"),
        "sparkline": chosen.get("sparkline") or (secondary.get("sparkline") if s_ok and secondary else None),
        "tier": tier,
        "tier_label": tier_label,
        "sources": sources,
        "cross_check": cross_check,
        "note": note,
    }


def first_friday(year: int, month: int) -> dt.date:
    first_day = dt.date(year, month, 1)
    offset = (4 - first_day.weekday()) % 7
    return first_day + dt.timedelta(days=offset)


def build_economic_calendar(today: dt.date) -> list[dict[str, Any]]:
    """Generate upcoming deterministic official macro release dates (next 30 days)."""
    events: list[dict[str, Any]] = []
    # Check current month and next month
    months = [(today.year, today.month)]
    if today.month == 12:
        months.append((today.year + 1, 1))
    else:
        months.append((today.year, today.month + 1))

    for y, m in months:
        last_dom = calendar.monthrange(y, m)[1]
        # 1. US Nonfarm Payrolls (BLS — typically 1st Friday of month, 21:30 BJT winter / 20:30 summer)
        nfp = first_friday(y, m)
        events.append({
            "date": nfp.isoformat(),
            "time_bjt": "21:30",
            "country": "US",
            "title": "美国非农就业与失业率（BLS）",
            "importance": "high",
            "agency": "美联储 / 美国劳工统计局",
            "source_url": "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm",
            "note": "常规每月首个周五发布（附美联储官方议息与经济日程入口）",
        })
        # 2. China CPI / PPI (NBS — typically around 9th-10th of month, 09:30 BJT)
        cn_cpi = dt.date(y, m, 9)
        events.append({
            "date": cn_cpi.isoformat(),
            "time_bjt": "09:30",
            "country": "CN",
            "title": "中国 CPI / PPI 月度数据（国家统计局）",
            "importance": "high",
            "agency": "国家统计局 (NBS)",
            "source_url": "https://www.stats.gov.cn/sj/zxfb/",
            "note": "常规每月 9–10 日发布，以统计局最新发布为准",
        })
        # 3. China LPR (PBOC — 20th of month, or next business day, 09:00 BJT)
        lpr = dt.date(y, m, 20)
        while lpr.weekday() >= 5:
            lpr += dt.timedelta(days=1)
        events.append({
            "date": lpr.isoformat(),
            "time_bjt": "09:00",
            "country": "CN",
            "title": "中国贷款市场报价利率 LPR（央行/外汇交易中心）",
            "importance": "high",
            "agency": "中国人民银行 / CFETS",
            "source_url": "https://www.chinamoney.com.cn/chinese/bklpr/",
            "note": "每月 20 日（遇节假日顺延）09:00 公布",
        })
        # 4. China Official PMI (NBS — last day of month, 09:30 BJT)
        pmi = dt.date(y, m, last_dom)
        events.append({
            "date": pmi.isoformat(),
            "time_bjt": "09:30",
            "country": "CN",
            "title": "中国官方制造业 / 非制造业 PMI（国家统计局）",
            "importance": "high",
            "agency": "国家统计局 (NBS)",
            "source_url": "https://www.stats.gov.cn/sj/zxfb/",
            "note": "每月末 09:30 公布",
        })

    horizon_end = today + dt.timedelta(days=32)
    upcoming = [e for e in events if today <= dt.date.fromisoformat(e["date"]) <= horizon_end]
    upcoming.sort(key=lambda x: (x["date"], x["time_bjt"]))
    return upcoming


def main() -> None:
    t0 = time.time()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)

    fred_ids = ["SP500", "NASDAQCOM", "DGS10", "DGS2", "DFII10", "T10Y2Y", "T10YIE", "VIXCLS", "DCOILWTICO", "DCOILBRENTEU"]
    fred_data: dict[str, dict[str, Any]] = {}

    tc_kline_specs: list[tuple[str, str, bool]] = [
        ("sh000001", "sh000001", False),
        ("sz399001", "sz399001", False),
        ("sh000300", "sh000300", False),
        ("sz399006", "sz399006", False),
        ("sh000688", "sh000688", False),
        ("hkHSI", "hkHSI", False),
        ("hkHSTECH", "hkHSTECH", False),
        ("usSP500", "us.INX", False),
        ("usIXIC", "us.IXIC", False),
        ("etf_sh510300", "sh510300", True),
        ("etf_sh510310", "sh510310", True),
        ("etf_sz159919", "sz159919", True),
        ("etf_sh510050", "sh510050", True),
        ("etf_sh510500", "sh510500", True),
        ("etf_sh512100", "sh512100", True),
    ]
    hist_map: dict[str, list[tuple[str, float]]] = {}

    with ThreadPoolExecutor(max_workers=16) as ex:
        fut_tencent = ex.submit(fetch_tencent_quotes)
        fut_sina = ex.submit(fetch_sina_quotes)
        fut_em = ex.submit(fetch_eastmoney_macro)
        fut_crypto = ex.submit(fetch_crypto)
        fut_news = ex.submit(fetch_all_announcements)
        fut_fred = {sid: ex.submit(fetch_fred_series, sid) for sid in fred_ids}
        fut_tc_kl = {key: ex.submit(fetch_tencent_kline, sym, qfq) for key, sym, qfq in tc_kline_specs}
        fut_xau_kl = ex.submit(fetch_sina_futures_kline, "XAU")
        fut_cnh_kl = ex.submit(fetch_sina_forex_kline, "fx_susdcnh")
        fut_cny_fb = ex.submit(fetch_yahoo_kline, "CNY=X", 1.0)
        fut_dxy_kl = ex.submit(fetch_yahoo_kline, "DX-Y.NYB", 1.0)
        fut_gc_kl = ex.submit(fetch_yahoo_kline, "GC=F", 1.0)
        fut_hg_kl = ex.submit(fetch_yahoo_kline, "HG=F", 100.0)
        fut_cl_kl = ex.submit(fetch_yahoo_kline, "CL=F", 1.0)
        fut_bz_kl = ex.submit(fetch_yahoo_kline, "BZ=F", 1.0)
        fut_btc_kl = ex.submit(fetch_kraken_daily_ohlc)

        tencent = fut_tencent.result()
        sina = fut_sina.result()
        em = fut_em.result()
        crypto = fut_crypto.result()
        announcements = fut_news.result()
        for sid, fut in fut_fred.items():
            fred_data[sid] = fut.result()
        for key, fut in fut_tc_kl.items():
            hist_map[key] = fut.result()
        hist_map["xau"] = fut_xau_kl.result()
        hist_map["usdcnh"] = fut_cnh_kl.result() or fut_cny_fb.result()
        hist_map["dxy"] = fut_dxy_kl.result()
        hist_map["gc"] = fut_gc_kl.result()
        hist_map["copper"] = fut_hg_kl.result()
        hist_map["wti"] = fut_cl_kl.result() or (fred_data.get("DCOILWTICO") or {}).get("history_rows") or []
        hist_map["brent"] = fut_bz_kl.result() or (fred_data.get("DCOILBRENTEU") or {}).get("history_rows") or []
        hist_map["btc"] = fut_btc_kl.result()
        hist_map["vix"] = (fred_data.get("VIXCLS") or {}).get("history_rows") or []
        hist_map["us10y"] = (fred_data.get("DGS10") or {}).get("history_rows") or []
        hist_map["us2y"] = (fred_data.get("DGS2") or {}).get("history_rows") or []
        hist_map["tips10y"] = (fred_data.get("DFII10") or {}).get("history_rows") or []
        hist_map["t10y2y"] = (fred_data.get("T10Y2Y") or {}).get("history_rows") or []
        hist_map["t10yie"] = (fred_data.get("T10YIE") or {}).get("history_rows") or []

    metrics: list[dict[str, Any]] = []

    # --- 1. 全球股指 (Equities) ---
    metrics.append(build_metric(
        "sh000001", "上证指数", "equities", "点", 2,
        tencent.get("sh000001"), sina.get("sh000001"), tolerance_pct=0.2,
        note="腾讯 + 新浪双源交叉验证"
    ))
    metrics.append(build_metric(
        "sz399001", "深证成指", "equities", "点", 2,
        tencent.get("sz399001"), sina.get("sz399001"), tolerance_pct=0.2,
        note="腾讯 + 新浪双源交叉验证"
    ))
    metrics.append(build_metric(
        "sh000300", "沪深300", "equities", "点", 2,
        tencent.get("sh000300"), sina.get("sh000300"), tolerance_pct=0.2,
        note="腾讯 + 新浪双源交叉验证"
    ))
    metrics.append(build_metric(
        "sz399006", "创业板指", "equities", "点", 2,
        tencent.get("sz399006"), sina.get("sz399006"), tolerance_pct=0.2,
        note="腾讯 + 新浪双源交叉验证"
    ))
    metrics.append(build_metric(
        "sh000688", "科创50", "equities", "点", 2,
        tencent.get("sh000688"), sina.get("sh000688"), tolerance_pct=0.2,
        note="腾讯 + 新浪双源交叉验证"
    ))
    metrics.append(build_metric(
        "hkHSI", "恒生指数", "equities", "点", 2,
        tencent.get("hkHSI"), sina.get("rt_hkHSI"), tolerance_pct=0.2,
        note="腾讯 + 新浪双源交叉验证"
    ))
    metrics.append(build_metric("hkHSTECH", "恒生科技", "equities", "点", 2, tencent.get("hkHSTECH"), note="中概/科技风险偏好"))
    metrics.append(build_metric(
        "usSP500", "标普500", "equities", "点", 2,
        tencent.get("usINX"), sina.get("gb_inx"), tolerance_pct=0.5,
        note="腾讯 + 新浪双源交叉验证"
    ))
    metrics.append(build_metric(
        "usIXIC", "纳斯达克综合", "equities", "点", 2,
        tencent.get("usIXIC"), sina.get("gb_ixic"), tolerance_pct=0.5,
        note="腾讯 + 新浪双源交叉验证"
    ))
    metrics.append(build_metric("vix", "VIX 波动率指数", "equities", "", 2, fred_data.get("VIXCLS"), note="CBOE 恐慌指数（FRED 官方收盘）"))

    # --- 2. 汇率与美元 (FX) ---
    metrics.append(build_metric("usdcnh", "离岸人民币 USDCNH", "fx", "", 4, sina.get("fx_susdcnh"), note="中美贸易摩擦与资本流动敏感指标"))
    metrics.append(build_metric("dxy", "美元指数 DXY", "fx", "", 2, sina.get("DINIW"), note="美元对一篮子主要货币"))

    # --- 3. 黄金、大宗与加密 (Commodities & Crypto) ---
    metrics.append(build_metric("xau", "伦敦现货黄金 XAU", "commodities", "美元/盎司", 2, sina.get("hf_XAU"), note="国际现货金价"))
    metrics.append(build_metric("gc", "COMEX 黄金期货", "commodities", "美元/盎司", 2, sina.get("hf_GC"), note="纽约期金主力"))
    metrics.append(build_metric(
        "wti", "WTI 原油", "commodities", "美元/桶", 2,
        sina.get("hf_CL"), fred_data.get("DCOILWTICO"), tolerance_pct=4.0,
        note="新浪实时期货 vs FRED 官方现货收盘对照（容差 4%）"
    ))
    metrics.append(build_metric(
        "brent", "布伦特原油", "commodities", "美元/桶", 2,
        sina.get("hf_OIL"), fred_data.get("DCOILBRENTEU"), tolerance_pct=4.0,
        note="新浪实时期货 vs FRED 官方现货收盘对照（容差 4%）"
    ))
    metrics.append(build_metric("copper", "COMEX 铜", "commodities", "美分/磅", 2, sina.get("hf_HG"), note="全球工业需求晴雨表"))
    metrics.append(build_metric(
        "btc", "比特币 BTC/USD", "commodities", "美元", 0,
        crypto.get("kraken"), crypto.get("coingecko"), tolerance_pct=1.5,
        note="Kraken 交易所 + CoinGecko 双源交叉验证"
    ))

    # --- 4. 美债与利率 (Rates & Yields) ---
    metrics.append(build_metric("us10y", "美国 10Y 国债收益率", "rates", "%", 2, fred_data.get("DGS10"), note="全球资产定价之锚（FRED 官方）"))
    metrics.append(build_metric("us2y", "美国 2Y 国债收益率", "rates", "%", 2, fred_data.get("DGS2"), note="对美联储利率路径最敏感（FRED 官方）"))
    metrics.append(build_metric("tips10y", "美国 10Y TIPS 实际利率", "rates", "%", 2, fred_data.get("DFII10"), note="黄金核心反向驱动因子（FRED 官方）"))
    metrics.append(build_metric("t10y2y", "美债 10Y-2Y 利差", "rates", "%", 2, fred_data.get("T10Y2Y"), note="收益率曲线形态（FRED 官方）"))
    metrics.append(build_metric("t10yie", "美国 10Y 通胀预期", "rates", "%", 2, fred_data.get("T10YIE"), note="Breakeven 通胀预期（FRED 官方）"))

    # --- 5. 国内宏观与利率 (China Macro) ---
    def em_item(key: str, field: str, prev_field: str | None, name: str, cat: str, unit: str, dec: int, src_url: str, note: str):
        block = em.get(key) or {}
        if not block.get("ok"):
            return build_metric(key, name, cat, unit, dec, {"ok": False, "error": block.get("error", "failed")}, note=note)
        rows = block["rows"]
        r0 = rows[0]
        r1 = rows[1] if len(rows) > 1 else None
        val = r0.get(field)
        if val is None:
            return build_metric(key, name, cat, unit, dec, {"ok": False, "error": f"missing {field}"}, note=note)
        val = float(val)
        prev = float(r1[field]) if (r1 and r1.get(field) is not None) else None
        chg = round(val - prev, 2) if prev is not None else None
        as_of = r0.get("TIME") or (r0.get("TRADE_DATE") or r0.get("REPORT_DATE") or "")[:10]
        spark = [float(r[field]) for r in reversed(rows) if r.get(field) is not None]
        return build_metric(
            f"cn_{key}_{field.lower()}", name, cat, unit, dec,
            {
                "ok": True,
                "value": val,
                "prev": prev,
                "change": chg,
                "pct": None,
                "as_of": as_of,
                "sparkline": spark,
                "source_name": "国家统计局/央行（东方财富数据中心镜像）",
                "source_url": src_url,
                "is_official": False,
            },
            note=note,
        )

    metrics.append(em_item("lpr", "LPR1Y", None, "中国 1年期 LPR", "rates", "%", 2, "https://www.chinamoney.com.cn/chinese/bklpr/", "央行授权外汇交易中心每月20日发布"))
    metrics.append(em_item("lpr", "LPR5Y", None, "中国 5年期以上 LPR", "rates", "%", 2, "https://www.chinamoney.com.cn/chinese/bklpr/", "房贷与中长期贷款基准"))
    metrics.append(em_item("cpi", "NATIONAL_SAME", None, "中国 CPI 同比", "cn_macro", "%", 1, "https://data.stats.gov.cn/", "全国居民消费价格指数同比"))
    metrics.append(em_item("pmi", "MAKE_INDEX", None, "中国制造业 PMI", "cn_macro", "", 1, "https://data.stats.gov.cn/", "50 为荣枯分界线"))
    metrics.append(em_item("pmi", "NMAKE_INDEX", None, "中国非制造业 PMI", "cn_macro", "", 1, "https://data.stats.gov.cn/", "服务业与建筑业景气度"))
    metrics.append(em_item("m2", "BASIC_CURRENCY_SAME", None, "中国 M2 同比", "cn_macro", "%", 1, "http://www.pbc.gov.cn/", "广义货币供应量增速"))
    metrics.append(em_item("gdp", "SUM_SAME", None, "中国 GDP 累计同比", "cn_macro", "%", 1, "https://data.stats.gov.cn/", "国内生产总值实际增速"))

    # Attach China LPR history rows for YTD bp computation
    lpr_rows = (em.get("lpr") or {}).get("rows") or []
    if lpr_rows:
        hist_map["cn_lpr_lpr1y"] = [
            ((r.get("TRADE_DATE") or "")[:10], float(r["LPR1Y"]))
            for r in reversed(lpr_rows)
            if r.get("TRADE_DATE") and r.get("LPR1Y") is not None
        ]
        hist_map["cn_lpr_lpr5y"] = [
            ((r.get("TRADE_DATE") or "")[:10], float(r["LPR5Y"]))
            for r in reversed(lpr_rows)
            if r.get("TRADE_DATE") and r.get("LPR5Y") is not None
        ]

    # Attach YTD (% for prices/indices/FX/commodities/VIX; bp for interest rates) & 20-day sparklines
    bp_ids = {"us10y", "us2y", "tips10y", "t10y2y", "t10yie", "cn_lpr_lpr1y", "cn_lpr_lpr5y"}
    for m in metrics:
        rows = hist_map.get(m["id"]) or []
        if not rows:
            continue
        mode = "bp" if m["id"] in bp_ids else "pct"
        ytd_info = compute_ytd(m.get("value"), m.get("as_of"), rows, mode=mode)
        if ytd_info:
            m.update(ytd_info)
        if not m.get("sparkline"):
            dec = int(m.get("decimals", 2))
            m["sparkline"] = [round(v, dec + 1) for _, v in rows[-20:]]

    # Audit summary
    tier_counts = {"official": 0, "cross_checked": 0, "single_source": 0, "conflict": 0, "unavailable": 0}
    for m in metrics:
        tier_counts[m["tier"]] = tier_counts.get(m["tier"], 0) + 1

    # --- 国家队代表性宽基 ETF 交易监控 ---
    etf_specs = [
        ("sh510300", "沪深300ETF（华泰柏瑞）", "510300"),
        ("sh510310", "沪深300ETF（易方达）", "510310"),
        ("sz159919", "沪深300ETF（嘉实）", "159919"),
        ("sh510050", "上证50ETF（华夏）", "510050"),
        ("sh510500", "中证500ETF（南方）", "510500"),
        ("sh512100", "中证1000ETF（南方）", "512100"),
    ]
    etf_items = []
    for code, label, short_code in etf_specs:
        q = tencent.get(code)
        if q and q.get("ok"):
            etf_ytd = compute_ytd(q["value"], q["as_of"], hist_map.get(f"etf_{code}") or [], mode="pct")
            item = {
                "code": short_code,
                "name": label,
                "price": q["value"],
                "pct": q["pct"],
                "amount_yi": q["amount_yi"],
                "as_of": q["as_of"],
                "url": q["source_url"],
            }
            if etf_ytd:
                item.update(etf_ytd)
            etf_items.append(item)
    total_etf_yi = round(sum(e["amount_yi"] for e in etf_items), 2)
    up_etf = sum(1 for e in etf_items if (e.get("pct") or 0) > 0)
    national_team_etfs = {
        "total_amount_yi": total_etf_yi,
        "up_count": up_etf,
        "total_count": len(etf_items),
        "as_of": etf_items[0]["as_of"] if etf_items else "",
        "note": "中央汇金常用核心宽基 ETF 成交额汇总（交易所行情直连，大额放量常对应护盘/调仓窗口）",
        "items": etf_items,
    }

    now = now_bjt()
    daily_lesson = build_lessons(
        metrics,
        announcements,
        now.date(),
        national_team_etfs=national_team_etfs,
    )
    ann_official = sum(1 for a in announcements if a.get("tier") == "official")
    ann_media = sum(1 for a in announcements if a.get("tier") == "media")

    payload = {
        "schema_version": "2.1",
        "generated_at_bjt": now.strftime("%Y-%m-%d %H:%M:%S GMT+8"),
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "duration_sec": round(time.time() - t0, 2),
        "audit": {
            "total_metrics": len(metrics),
            "tier_counts": tier_counts,
            "announcements_total": len(announcements),
            "announcements_official": ann_official,
            "announcements_media": ann_media,
            "pipeline": "deterministic_script_only_no_ai",
            "color_convention": "red_up_green_down",
        },
        "metrics": metrics,
        "national_team_etfs": national_team_etfs,
        "announcements": announcements,
        "daily_lesson": daily_lesson,
        "calendar": build_economic_calendar(now.date()),
    }

    latest_path = DATA_DIR / "latest.json"
    latest_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    hist_path = HISTORY_DIR / f"{now.strftime('%Y-%m-%d')}.json"
    hist_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"[OK] Wrote {latest_path} ({len(metrics)} metrics, {len(announcements)} announcements in {payload['duration_sec']}s)")
    print(f"     Tiers: {tier_counts} | Official news: {ann_official}, Media: {ann_media}")
    print(f"     Today's lesson: {daily_lesson['today']['title']}")


if __name__ == "__main__":
    main()
