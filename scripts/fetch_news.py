#!/usr/bin/env python3
"""
Official Announcements & Authoritative Financial News Fetcher.
Strict whitelist only — zero unverified rumors or self-media.
"""

from __future__ import annotations

import datetime as dt
import email.utils
import html as html_lib
import json
import re
import subprocess
import urllib.parse
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from typing import Any

UA = "Mozilla/5.0 (compatible; MacroPulseBot/1.0; +https://github.com/Badwritten-cn/macro-pulse)"


def curl_get(url: str, timeout: int = 12) -> tuple[int, bytes]:
    cmd = ["curl", "-sS", "-L", "--max-time", str(timeout), "-A", UA, "-w", "\n%{http_code}", url]
    try:
        p = subprocess.run(cmd, capture_output=True, timeout=timeout + 3)
        if p.returncode != 0 or b"\n" not in p.stdout:
            return 0, b""
        body, code = p.stdout.rsplit(b"\n", 1)
        return int(code.decode("ascii", "ignore").strip() or "0"), body
    except Exception:
        return 0, b""


def parse_rss_date(raw: str | None) -> str:
    if not raw:
        return ""
    raw = raw.strip()
    try:
        parsed = email.utils.parsedate_to_datetime(raw)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        bjt = parsed.astimezone(dt.timezone(dt.timedelta(hours=8)))
        return bjt.strftime("%Y-%m-%d %H:%M")
    except Exception:
        m = re.search(r"(\d{4}-\d{2}-\d{2})", raw)
        return m.group(1) if m else raw[:16]


def infer_tags(title: str) -> list[str]:
    t = title.lower()
    tags = []
    if any(k in t for k in ["rate", "lpr", "fomc", "monetary", "货币", "利率", "降息", "加息", "discount", "美联储", "通胀", "cpi", "inflation"]):
        tags.append("货币与利率")
    if any(k in t for k in ["tariff", "trade", "export", "sanction", "关税", "贸易", "出口", "管制", "icts", "ustr", "bis"]):
        tags.append("贸易与管制")
    if any(k in t for k in ["stability", "bank", "credit", "金融稳定", "银行", "存单", "信贷", "m2", "社融", "监管", "sec"]):
        tags.append("金融监管")
    if any(k in t for k in ["pmi", "gdp", "jobs", "employment", "经济", "统计", "就业", "消费", "growth", "recession"]):
        tags.append("宏观增长")
    if any(k in t for k in ["gold", "oil", "dollar", "黄金", "原油", "汇率", "美元", "人民币", "yield", "treasury"]):
        tags.append("大类资产")
    return tags or ["综合要情"]


def fetch_pboc() -> list[dict[str, Any]]:
    url = "http://www.pbc.gov.cn/goutongjiaoliu/113456/113469/index.html"
    code, body = curl_get(url)
    if code != 200:
        return []
    text = body.decode("utf-8", "ignore")
    items = []
    seen = set()
    for href, raw_title in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', text, re.S):
        if "/113469/" not in href or "index.html" not in href:
            continue
        title = html_lib.unescape(re.sub(r"<[^>]+>", "", raw_title)).strip()
        if len(title) < 6:
            continue
        full_url = urllib.parse.urljoin("https://www.pbc.gov.cn/", href)
        if full_url in seen:
            continue
        seen.add(full_url)
        m = re.search(r"/(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})", href)
        pub = f"{m.group(1)}-{m.group(2)}-{m.group(3)} {m.group(4)}:{m.group(5)}" if m else ""
        items.append({
            "title": title,
            "agency": "中国人民银行 (PBOC)",
            "country": "CN",
            "tier": "official",
            "tier_label": "官方一手",
            "published_at": pub,
            "url": full_url,
            "tags": infer_tags(title),
        })
        if len(items) >= 6:
            break
    return items


def fetch_nbs() -> list[dict[str, Any]]:
    url = "https://www.stats.gov.cn/sj/zxfb/"
    code, body = curl_get(url)
    if code != 200:
        return []
    text = body.decode("utf-8", "ignore")
    items = []
    seen = set()
    for href, raw_title in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', text, re.S):
        if "/t202" not in href:
            continue
        title = html_lib.unescape(re.sub(r"<[^>]+>", "", raw_title)).strip()
        if len(title) < 6 or title.endswith("..."):
            continue
        full_url = urllib.parse.urljoin(url, href)
        if full_url in seen:
            continue
        seen.add(full_url)
        m = re.search(r"t(\d{4})(\d{2})(\d{2})_", href)
        pub = f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else ""
        items.append({
            "title": title,
            "agency": "国家统计局 (NBS)",
            "country": "CN",
            "tier": "official",
            "tier_label": "官方一手",
            "published_at": pub,
            "url": full_url,
            "tags": infer_tags(title),
        })
        if len(items) >= 6:
            break
    return items


def fetch_fed_rss() -> list[dict[str, Any]]:
    url = "https://www.federalreserve.gov/feeds/press_monetary.xml"
    code, body = curl_get(url)
    if code != 200:
        return []
    try:
        root = ET.fromstring(body)
    except Exception:
        return []
    items = []
    for node in root.findall(".//item")[:5]:
        title = (node.findtext("title") or "").strip()
        link = (node.findtext("link") or "").strip()
        pub = parse_rss_date(node.findtext("pubDate"))
        if not title or not link:
            continue
        items.append({
            "title": title,
            "agency": "美联储 (Federal Reserve)",
            "country": "US",
            "tier": "official",
            "tier_label": "官方一手",
            "published_at": pub,
            "url": link,
            "tags": infer_tags(title),
        })
    return items


def fetch_federal_register(agency_slug: str, agency_label: str) -> list[dict[str, Any]]:
    url = f"https://www.federalregister.gov/api/v1/documents.json?conditions%5Bagencies%5D%5B%5D={agency_slug}&per_page=3"
    code, body = curl_get(url)
    if code != 200:
        return []
    try:
        j = json.loads(body.decode("utf-8", "ignore"))
    except Exception:
        return []
    items = []
    for doc in (j.get("results") or [])[:3]:
        title = (doc.get("title") or "").strip()
        link = (doc.get("html_url") or "").strip()
        pub = (doc.get("publication_date") or "").strip()
        if not title or not link:
            continue
        items.append({
            "title": title,
            "agency": agency_label,
            "country": "US",
            "tier": "official",
            "tier_label": "官方一手",
            "published_at": pub,
            "url": link,
            "tags": infer_tags(title),
        })
    return items


def fetch_cnbc_macro() -> list[dict[str, Any]]:
    url = "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=20910258"
    code, body = curl_get(url)
    if code != 200:
        return []
    try:
        root = ET.fromstring(body)
    except Exception:
        return []
    items = []
    for node in root.findall(".//item")[:6]:
        title = (node.findtext("title") or "").strip()
        link = (node.findtext("link") or "").strip()
        pub = parse_rss_date(node.findtext("pubDate"))
        if not title or not link:
            continue
        items.append({
            "title": title,
            "agency": "CNBC 全球宏观",
            "country": "GLOBAL",
            "tier": "media",
            "tier_label": "权威媒体",
            "published_at": pub,
            "url": link,
            "tags": infer_tags(title),
        })
    return items


def fetch_all_announcements() -> list[dict[str, Any]]:
    tasks = [
        fetch_pboc,
        fetch_nbs,
        fetch_fed_rss,
        lambda: fetch_federal_register("industry-and-security-bureau", "美国商务部 BIS (联邦公报)"),
        lambda: fetch_federal_register("trade-representative-office-of-united-states", "美国贸易代表 USTR (联邦公报)"),
        fetch_cnbc_macro,
    ]
    all_items: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(fn) for fn in tasks]
        for f in futs:
            try:
                all_items.extend(f.result())
            except Exception:
                continue

    # Deduplicate & sort newest first
    dedup: dict[str, dict[str, Any]] = {}
    for it in all_items:
        dedup[it["url"]] = it
    result = list(dedup.values())
    result.sort(key=lambda x: x.get("published_at") or "", reverse=True)
    return result
