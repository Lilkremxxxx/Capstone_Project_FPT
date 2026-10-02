#!/usr/bin/env python3
"""
Tin Nhanh Chung Khoan (TNCK - Báo Đầu Tư Chứng Khoán) Crawler.
Crawls domestic financial news strictly for the 48 tickers in stocks_universe.json from 2016-01-01 to present.

Target Source: Tin Nhanh Chứng Khoán (tinnhanhchungkhoan.vn)
Authority: Cơ quan ngôn luận của Bộ Kế hoạch và Đầu tư (Chuyên trang thị trường chứng khoán).
Scope: 48 Tickers, 100% Domestic Equities & Financial News.
"""

from __future__ import annotations
import argparse
import json
import time
import requests
import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
OUT_PARQUET = DATA_DIR / "news_tinnhanhchungkhoan.parquet"
OUT_CSV = DATA_DIR / "news_tinnhanhchungkhoan.csv"

# Pre-mapped Tag IDs for the 48 tickers on tinnhanhchungkhoan.vn
TAG_MAP: Dict[str, int] = {
    'ACB': 111152, 'BID': 115202, 'BVH': 111963, 'CII': 149177, 'CTG': 111153,
    'DCM': 111116, 'DGC': 109024, 'DPM': 109532, 'DXG': 108481, 'FPT': 112393,
    'FRT': 106826, 'GAS': 141663, 'GMD': 106956, 'HAG': 113802, 'HAH': 107435,
    'HDB': 107052, 'HPG': 113314, 'HSG': 113313, 'ITA': 111365, 'KBC': 107109,
    'KDH': 47480,  'LPB': 111151, 'MBB': 111154, 'MSN': 112875, 'MWG': 114041,
    'NKG': 109387, 'NVL': 107148, 'PDR': 106863, 'PLX': 74055,  'PNJ': 110212,
    'POW': 107216, 'PVD': 74409,  'SAB': 106975, 'SBT': 78886,  'SHB': 110281,
    'SSI': 81154,  'STB': 81279,  'TCB': 112874, 'VCB': 100572, 'VCI': 111394,
    'VHM': 106941, 'VIB': 107234, 'VIC': 101036, 'VJC': 102532, 'VND': 111397,
    'VNM': 102660, 'VPB': 107236, 'VRE': 103292
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "X-Requested-With": "XMLHttpRequest"
}


def crawl_ticker_tnck(ticker: str, tag_id: int, min_year: int = 2016, max_pages: int = 50) -> List[Dict[str, Any]]:
    records = []
    seen_urls = set()
    min_timestamp = datetime(min_year, 1, 1).timestamp()

    for page in range(1, max_pages + 1):
        url = f"https://api.tinnhanhchungkhoan.vn/api/morenews-tag-0-{page}.html?phrase={ticker}&tag_id={tag_id}"
        try:
            resp = requests.get(url, headers=HEADERS, timeout=12)
            if not resp.ok:
                break
            res_data = resp.json()
            contents = res_data.get("data", {}).get("contents", [])
            load_more = res_data.get("data", {}).get("load_more", False)
            if not contents:
                break

            hit_time_limit = False
            for it in contents:
                pub_ts = it.get("date", 0)
                if pub_ts < min_timestamp:
                    hit_time_limit = True
                    break

                rel_url = it.get("url", "")
                if not rel_url:
                    continue
                full_url = "https://www.tinnhanhchungkhoan.vn" + rel_url if rel_url.startswith("/") else rel_url
                if full_url in seen_urls:
                    continue
                seen_urls.add(full_url)

                dt_str = datetime.fromtimestamp(pub_ts).strftime("%Y-%m-%d %H:%M:%S")
                title = it.get("title", "").strip()
                sapo = it.get("description", "").strip()

                records.append({
                    "url": full_url,
                    "ticker": ticker,
                    "title": title,
                    "publish_time": dt_str,
                    "source": "tinnhanhchungkhoan",
                    "sapo": sapo
                })

            if hit_time_limit or not load_more:
                break

            time.sleep(0.08)
        except Exception as e:
            # Short backoff
            time.sleep(0.5)
            continue

    return records


def main():
    parser = argparse.ArgumentParser(description="Crawl Tin Nhanh Chung Khoan for 48 tickers")
    parser.add_argument("--min-year", type=int, default=2016, help="Earliest year to crawl (default: 2016)")
    parser.add_argument("--max-pages", type=int, default=50, help="Max pages per ticker (default: 50)")
    parser.add_argument("--stocks", type=str, default=None, help="Filter specific stocks, comma-separated")
    args = parser.parse_args()

    tickers = sorted(list(TAG_MAP.keys()))
    if args.stocks:
        filter_set = {s.strip().upper() for s in args.stocks.split(",")}
        tickers = [t for t in tickers if t in filter_set]

    print("=" * 70)
    print(f"TIN NHANH CHỨNG KHOÁN CRAWLER (BÁO ĐẦU TƯ)")
    print(f"Tổng số mã: {len(tickers)} | Từ năm: {args.min_year} -> Nay")
    print(f"Mục tiêu lưu trữ: {OUT_PARQUET}")
    print("=" * 70)

    all_articles = []
    t0 = time.time()

    for idx, ticker in enumerate(tickers, 1):
        tag_id = TAG_MAP[ticker]
        t_start = time.time()
        arts = crawl_ticker_tnck(ticker, tag_id, min_year=args.min_year, max_pages=args.max_pages)
        all_articles.extend(arts)
        dur = time.time() - t_start
        earliest = arts[-1]["publish_time"][:10] if arts else "N/A"
        print(f"[{idx:2d}/{len(tickers)}] {ticker:4s} (tag={tag_id}): {len(arts):4d} bài | Sớm nhất: {earliest} | ({dur:.1f}s)")

    df = pd.DataFrame(all_articles)
    if not df.empty:
        df.drop_duplicates(subset=["url"], inplace=True)
        df.sort_values(by=["ticker", "publish_time"], ascending=[True, False], inplace=True)
        df.to_parquet(OUT_PARQUET, index=False)
        df.to_csv(OUT_CSV, index=False, encoding="utf-8")

    total_time = time.time() - t0
    print("=" * 70)
    print(f"✅ HOÀN TẤT CRAWL TIN NHANH CHỨNG KHOÁN!")
    print(f"Tổng số bài báo thu thập: {len(df):,}")
    print(f"Thời gian thực hiện: {total_time:.1f} giây")
    print(f"File kết quả: {OUT_PARQUET}")
    print("=" * 70)


if __name__ == "__main__":
    main()
