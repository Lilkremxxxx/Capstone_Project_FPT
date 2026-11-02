#!/usr/bin/env python3
"""
Master News Link Crawler for Vietnamese Equities.
Crawls article links and metadata (URL, Title, Timestamp, Source) for 48 stocks from:
  1. CafeF (Search Archive + Brand-Name Aliases)
  2. Vietstock (Dedicated Corporate Announcements & Event API)

Outputs consolidated datasets:
  - data/news_links.csv
  - data/news_links.parquet
"""

from __future__ import annotations
import argparse
import json
import re
import time
import requests
import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

OUT_CSV = DATA_DIR / "news_links.csv"
OUT_PARQUET = DATA_DIR / "news_links.parquet"

# Brand-name alias map for CafeF search
BRAND_ALIASES: Dict[str, List[str]] = {
    "VCB": ["Vietcombank"], "BID": ["BIDV"], "CTG": ["VietinBank"],
    "TCB": ["Techcombank"], "MBB": ["MB Bank", "Quân đội"], "ACB": ["Ngân hàng TMCP Á Châu", "Ngân hàng Á Châu"],
    "VPB": ["VPBank"], "HDB": ["HDBank"], "STB": ["Sacombank"], "VIB": [],
    "SHB": ["Sài Gòn Hà Nội"], "LPB": ["LPBank", "LienVietPostBank"],
    "VHM": ["Vinhomes"], "VIC": ["Vingroup"], "VRE": ["Vincom Retail"],
    "KDH": ["Khang Điền"], "PDR": ["Phát Đạt"], "DXG": ["Đất Xanh"], "KBC": ["Kinh Bắc"],
    "HPG": ["Hòa Phát"], "HSG": ["Hoa Sen"], "NKG": ["Nam Kim"],
    "FPT": ["FPT Corporation"], "MWG": ["Thế Giới Di Động"], "FRT": ["FPT Retail"], "PNJ": ["Vàng bạc Đá quý Phú Nhuận", "Vàng Phú Nhuận"],
    "VNM": ["Vinamilk"], "MSN": ["Masan"], "SAB": ["Sabeco"],
    "GAS": ["PV GAS", "PVGas"], "PLX": ["Petrolimex"], "POW": ["PV Power"], "PVD": ["PV Drilling"],
    "DGC": ["Đức Giang"], "DCM": ["Đạm Cà Mau"], "DPM": ["Đạm Phú Mỹ"],
    "GMD": ["Gemadept"], "HAH": ["Hải An"], "VJC": ["Vietjet", "Vietjet Air"],
    "SSI": ["SSI Securities"], "VND": ["VNDirect"], "VCI": ["Vietcap"],
    "NVL": ["Novaland"], "HAG": ["Hoàng Anh Gia Lai", "HAGL"],
    "BVH": ["Bảo Việt", "Baoviet"], "SBT": ["Thành Thành Công"], "CII": [], "ITA": ["Tân Tạo"]
}


def load_universe(tickers_arg: Optional[str] = None) -> List[str]:
    with open(PROJECT_ROOT / "stocks_universe.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    all_tickers = []
    for cat in data["categories"].values():
        all_tickers.extend(cat["symbols"])
    all_tickers = sorted(list(set(all_tickers)))
    if tickers_arg:
        filter_list = [t.strip().upper() for t in tickers_arg.split(",")]
        all_tickers = [t for t in all_tickers if t in filter_list]
    return all_tickers


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 1. CAFEF LINK CRAWLER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def _extract_cafef_time(link: str) -> str:
    m188 = re.search(r"-188(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})\d+\.chn", link)
    if m188:
        yy, mm, dd, hh, mn = m188.groups()
        return f"20{yy}-{mm}-{dd} {hh}:{mn}:00"
    myear = re.search(r"-(20\d{2})(\d{2})(\d{2})(\d{2})(\d{2})\d+\.chn", link)
    if myear:
        yyyy, mm, dd, hh, mn = myear.groups()
        return f"{yyyy}-{mm}-{dd} {hh}:{mn}:00"
    return ""


def crawl_cafef_ticker(ticker: str, max_pages: int = 22, alias_pages: int = 40) -> List[Dict[str, Any]]:
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    articles = []
    seen_urls = set()

    def _scrape_query(query: str, pages: int, is_ticker: bool):
        consecutive_empty = 0
        for p in range(1, pages + 1):
            url = f"https://cafef.vn/tim-kiem.chn?keywords={query}" if p == 1 else f"https://cafef.vn/tim-kiem/trang-{p}.chn?keywords={query}"
            try:
                r = requests.get(url, headers=headers, timeout=12)
                if not r.ok:
                    consecutive_empty += 1
                    if consecutive_empty >= 3:
                        break
                    continue
                soup = BeautifulSoup(r.text, "html.parser")
                items = soup.find_all("div", class_="item")
                if not items:
                    consecutive_empty += 1
                    if consecutive_empty >= 3:
                        break
                    continue
                else:
                    consecutive_empty = 0

                for it in items:
                    h3 = it.find("h3")
                    if not h3 or not h3.find("a"):
                        continue
                    a = h3.find("a")
                    title = a.text.strip()
                    link = a["href"]
                    if link.startswith("/"):
                        link = "https://cafef.vn" + link
                    if link in seen_urls:
                        continue

                    sapo = it.find("p", class_="sapo")
                    sapo_text = sapo.text.strip() if sapo else ""

                    if is_ticker:
                        pat = r"\b" + re.escape(ticker) + r"\b"
                        if not (re.search(pat, title.upper()) or re.search(pat, sapo_text.upper())):
                            continue
                    else:
                        combined_text = (title + " " + sapo_text).lower()
                        # Strict negative blacklist to reject common false positives
                        if ticker == "ACB" and any(bad in combined_text for bad in ["châu á", "hòn ngọc á châu", "nguyên liệu á châu", "vua hài"]):
                            continue
                        if ticker == "PNJ" and any(bad in combined_text for bad in ["quận phú nhuận", "q. phú nhuận", "ubnd quận"]):
                            continue
                        pat_ticker = r"\b" + re.escape(ticker) + r"\b"
                        pat_query = r"\b" + re.escape(query.strip()) + r"\b"
                        if not (re.search(pat_ticker, title.upper()) or re.search(pat_query, combined_text, re.I)):
                            continue

                    seen_urls.add(link)
                    pub_time = _extract_cafef_time(link)
                    articles.append({
                        "ticker": ticker,
                        "title": title,
                        "publish_time": pub_time,
                        "url": link,
                        "source": "cafef_search"
                    })
                time.sleep(0.15)
            except Exception:
                consecutive_empty += 1
                if consecutive_empty >= 3:
                    break

    # 1. Ticker search
    _scrape_query(ticker, max_pages, is_ticker=True)
    # 2. Aliases search
    for alias in BRAND_ALIASES.get(ticker, []):
        if alias:
            _scrape_query(alias, alias_pages, is_ticker=False)

    return articles


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 2. VIETSTOCK LINK CRAWLER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def crawl_vietstock(tickers: List[str], max_pages: int = 40) -> List[Dict[str, Any]]:
    session = requests.Session()
    r0 = session.get("https://finance.vietstock.vn/FPT/tin-tuc-su-kien.htm", headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    soup = BeautifulSoup(r0.text, "html.parser")
    token_input = soup.find("input", {"name": "__RequestVerificationToken"})
    if not token_input:
        print("[!] Không lấy được token Vietstock, bỏ qua Vietstock.")
        return []

    token = token_input["value"]
    headers = {
        "User-Agent": "Mozilla/5.0",
        "X-Requested-With": "XMLHttpRequest",
        "__RequestVerificationToken": token,
    }

    all_links = []
    for i, ticker in enumerate(tickers, 1):
        t_count = 0
        for page in range(1, max_pages + 1):
            data = {"code": ticker, "type": "1", "page": str(page), "pageSize": "20"}
            try:
                resp = session.post("https://finance.vietstock.vn/data/getnews", data=data, headers=headers, timeout=12)
                if not resp.ok:
                    break
                items = resp.json()
                if not items:
                    break
                for it in items:
                    m = re.search(r"\d+", it.get("PublishTime", ""))
                    dt_str = datetime.fromtimestamp(int(m.group()) / 1000).strftime("%Y-%m-%d %H:%M:%S") if m else ""
                    rel_url = it.get("URL", "")
                    full_url = "https://vietstock.vn" + rel_url if rel_url.startswith("/") else rel_url
                    all_links.append({
                        "ticker": ticker,
                        "title": it.get("Title", "").strip(),
                        "publish_time": dt_str,
                        "url": full_url,
                        "source": "vietstock",
                    })
                    t_count += 1
            except Exception:
                break
            time.sleep(0.05)
        print(f"  [{i}/{len(tickers)}] Vietstock {ticker}: {t_count} links")

    return all_links


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# MAIN RUNNER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def main():
    parser = argparse.ArgumentParser(description="Unified Financial News Links Crawler")
    parser.add_argument("--stocks", type=str, default=None, help="Filter tickers, comma separated")
    parser.add_argument("--source", type=str, default="both", choices=["both", "cafef", "vietstock"], help="Sources to crawl")
    parser.add_argument("--cafef-pages", type=int, default=22)
    parser.add_argument("--alias-pages", type=int, default=40)
    parser.add_argument("--vietstock-pages", type=int, default=40)
    args = parser.parse_args()

    tickers = load_universe(args.stocks)
    print(f"{'='*60}\nMASTER NEWS LINKS CRAWLER — {len(tickers)} STOCKS\n{'='*60}")

    collected_records = []

    # 1. CafeF
    if args.source in ("both", "cafef"):
        print(f"\n[*] Thu thập CafeF cho {len(tickers)} mã...")
        for i, ticker in enumerate(tickers, 1):
            t0 = time.time()
            articles = crawl_cafef_ticker(ticker, max_pages=args.cafef_pages, alias_pages=args.alias_pages)
            collected_records.extend(articles)
            print(f"  [{i}/{len(tickers)}] CafeF {ticker}: {len(articles)} links ({time.time() - t0:.1f}s)")

    # 2. Vietstock
    if args.source in ("both", "vietstock"):
        print(f"\n[*] Thu thập Vietstock cho {len(tickers)} mã...")
        vs_articles = crawl_vietstock(tickers, max_pages=args.vietstock_pages)
        collected_records.extend(vs_articles)

    df_new = pd.DataFrame(collected_records)

    # Gộp với dữ liệu hiện có (nếu có)
    if OUT_CSV.exists():
        df_old = pd.read_csv(OUT_CSV)
        df_all = pd.concat([df_old, df_new], ignore_index=True)
    else:
        df_all = df_new

    # Khử trùng URL
    df_all.drop_duplicates(subset=["url"], inplace=True)
    df_all.sort_values(by=["ticker", "publish_time"], ascending=[True, False], inplace=True)

    # Lưu lại
    df_all.to_csv(OUT_CSV, index=False, encoding="utf-8")
    df_all.to_parquet(OUT_PARQUET, index=False)

    print(f"\n{'='*60}")
    print(f"HOÀN TẤT THU THẬP LINK")
    print(f"Tổng links: {len(df_all):,}")
    print(f"Phân bổ:\n{df_all['source'].value_counts().to_string()}")
    print(f"File CSV:     {OUT_CSV}")
    print(f"File Parquet: {OUT_PARQUET}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
