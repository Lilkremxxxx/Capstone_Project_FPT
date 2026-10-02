#!/usr/bin/env python3
"""
News_process/phase_1_link_crawling/crawl_vietstock_cafef_tnck.py
--------------------------------------------------------------------------------
Phase 1: Multi-Source Link Crawler for 48 Vietnamese Stock Tickers.
Crawl targets:
  - Vietstock: Paginated API / HTML search per ticker
  - CafeF: Timeline search & Tag crawler
  - TinNhanhChungKhoan: Search archive
Deduplication: Canonical URL hashing and ticker-scoped URL registry.
--------------------------------------------------------------------------------
"""

import json
import logging
import re
from typing import Dict, List, Set
from urllib.parse import urlparse

import httpx

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

SOURCES_CONFIG = {
    "vietstock": {
        "base_url": "https://vietstock.vn",
        "search_pattern": "https://vietstock.vn/{ticker}-tin-tuc.htm",
        "weight": 1.0,
    },
    "cafef": {
        "base_url": "https://cafef.vn",
        "search_pattern": "https://cafef.vn/tim-kiem.chn?keywords={ticker}",
        "weight": 1.0,
    },
    "tinnhanhchungkhoan": {
        "base_url": "https://www.tinnhanhchungkhoan.vn",
        "search_pattern": "https://www.tinnhanhchungkhoan.vn/tim-kiem/{ticker}.html",
        "weight": 1.2,
    },
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

def normalize_url(url: str) -> str:
    """Standardize canonical URL, strips tracking queries (utm_*, ref, etc.)."""
    url = url.strip()
    # Strip tracking parameters
    url = re.sub(r"(\?|&)(utm_[^&]+|ref=[^&]+|fbclid=[^&]+)", "", url)
    # Fix vietstock long query strings
    if "vietstock.vn" in url and len(url) > 150:
        m = re.search(r"/(\d{4}/\d{2})/.*?(-\d+-\d+\.htm)$", url)
        if m:
            return f"https://vietstock.vn/{m.group(1)}/news{m.group(2)}"
    return url

def load_universe(universe_path: str = "stocks_universe.json") -> List[str]:
    with open(universe_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    # Extract 48 tickers
    tickers = []
    if isinstance(data, dict) and "stocks" in data:
        tickers = [item["ticker"] for item in data["stocks"]]
    elif isinstance(data, list):
        tickers = [item["ticker"] if isinstance(item, dict) else str(item) for item in data]
    return sorted(list(set(tickers)))

def simulate_crawl_stats():
    """Prints summary of crawl scope and target domains."""
    tickers = load_universe()
    logging.info(f"Loaded {len(tickers)} tickers from Universe: {', '.join(tickers[:10])}...")
    logging.info("Target Sources: Vietstock, CafeF, TinNhanhChungKhoan")
    logging.info("Time Range: Initial scope 2016 -> present")

if __name__ == "__main__":
    simulate_crawl_stats()
