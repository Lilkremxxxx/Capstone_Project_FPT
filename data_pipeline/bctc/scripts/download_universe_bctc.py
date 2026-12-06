# -*- coding: utf-8 -*-
"""Multi-threaded downloader for full financial statements (BCTC) of 48 universe stocks (2020 - Q2/2026)."""

import os
import sys
import json
import time
import hashlib
from typing import List, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data", "raw", "pdf")
os.makedirs(DATA_DIR, exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
}


def load_universe(universe_path: str = None) -> List[str]:
    if universe_path is None:
        candidates = [
            "universe_part1.json",
            "universe_part2.json",
            "Stock_universe.json",
            "../Stock_universe.json",
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "Stock_universe.json")
        ]
        for c in candidates:
            if os.path.exists(c):
                universe_path = c
                break

    if universe_path and os.path.exists(universe_path):
        with open(universe_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return sorted(data.get("symbols_list", []))
    return []


def generate_candidate_urls(ticker: str, year: int, quarter_num: int) -> List[str]:
    """Generates all prioritized candidate download URLs for a ticker, year, and quarter."""
    sym = ticker.upper()
    yr = year
    q = quarter_num

    urls = []
    exchanges = ["HOSE", "HNX", "UPCOM"]

    for ex in exchanges:
        # Consolidated (Hop nhat)
        urls.append(f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q}/{sym}_Baocaotaichinh_Q{q}_{yr}_Hopnhat.pdf")
        urls.append(f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q}/{sym}_BCTC_Q{q}_{yr}_Hopnhat.pdf")
        urls.append(f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q}/{sym}_BCTC_Q{q}_{yr}_HN.pdf")
        urls.append(f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q}/{sym}_Baocaotaichinh_Q{q}_{yr}_HN.pdf")
        urls.append(f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q}/{sym}_Baocaotaichinh_Q{q}_{yr}.pdf")
        urls.append(f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q}/{sym}_BCTC_Q{q}_{yr}.pdf")

        # Parent (Rieng)
        urls.append(f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q}/{sym}_Baocaotaichinh_Q{q}_{yr}_Rieng.pdf")
        urls.append(f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q}/{sym}_BCTC_Q{q}_{yr}_Rieng.pdf")
        urls.append(f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q}/{sym}_BCTC_Q{q}_{yr}_Congtyme.pdf")

    # CafeF MediaCDN pattern
    urls.append(f"https://cafef1.mediacdn.vn/download/{yr}/{q}/{sym}_BCTC_Q{q}_{yr}.pdf")
    urls.append(f"https://cafef1.mediacdn.vn/download/{yr}/{q}/{sym}_BCTC_Q{q}_{yr}_HopNhat.pdf")

    return urls


def is_valid_pdf(content: bytes) -> bool:
    if not content or len(content) < 5000:
        return False
    return content.startswith(b"%PDF")


def download_single_target(ticker: str, year: int, quarter: str, session: requests.Session) -> Tuple[str, int, str, str]:
    """Downloads one quarterly BCTC if not already present on disk."""
    q_num = int(quarter.replace("Q", ""))
    target_dir = os.path.join(DATA_DIR, str(year), quarter, ticker.upper())
    os.makedirs(target_dir, exist_ok=True)

    # Check local existing file
    existing = [f for f in os.listdir(target_dir) if f.endswith(".pdf") and os.path.getsize(os.path.join(target_dir, f)) > 5000]
    if existing:
        return (ticker, year, quarter, f"EXISTS ({existing[0]})")

    candidates = generate_candidate_urls(ticker, year, q_num)

    for url in candidates:
        try:
            r = session.get(url, headers=HEADERS, timeout=8)
            if r.status_code == 200 and is_valid_pdf(r.content):
                sha256 = hashlib.sha256(r.content).hexdigest()
                dest_path = os.path.join(target_dir, f"{sha256}.pdf")
                with open(dest_path, "wb") as f:
                    f.write(r.content)
                return (ticker, year, quarter, f"DOWNLOADED ({len(r.content):,} bytes from {url})")
        except Exception:
            pass

    return (ticker, year, quarter, "NOT_FOUND")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Download financial statements for 48 universe stocks (2020-2026 Q2)")
    parser.add_argument("--tickers", nargs="+", default=None, help="Filter specific tickers (default: all 48)")
    parser.add_argument("--start-year", type=int, default=2020)
    parser.add_argument("--end-year", type=int, default=2026)
    parser.add_argument("--workers", type=int, default=8, help="Concurrent download threads")
    args = parser.parse_args()

    symbols = load_universe()
    if args.tickers:
        symbols = [s.upper() for s in args.tickers if s.upper() in symbols or True]

    # Generate all target quarters: 2020 Q1 to 2026 Q2
    targets = []
    for y in range(args.start_year, args.end_year + 1):
        for q in ["Q1", "Q2", "Q3", "Q4"]:
            if y == 2026 and q in ["Q3", "Q4"]:
                continue
            for s in symbols:
                targets.append((s, y, q))

    print("=" * 65)
    print("[*] BCTC DOWNLOAD PIPELINE: 48 UNIVERSE STOCKS")
    print(f"[*] Total Tickers: {len(symbols)}")
    print(f"[*] Target Range : {args.start_year} Q1 -> {args.end_year} Q2")
    print(f"[*] Total Target Documents: {len(targets)}")
    print(f"[*] Concurrency Workers: {args.workers}")
    print("=" * 65)

    session = requests.Session()
    adapter = requests.adapters.HTTPAdapter(pool_connections=20, pool_maxsize=20, max_retries=2)
    session.mount("https://", adapter)
    session.mount("http://", adapter)

    downloaded = 0
    already_exists = 0
    not_found = 0

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        future_map = {
            executor.submit(download_single_target, s, y, q, session): (s, y, q)
            for s, y, q in targets
        }

        for idx, future in enumerate(as_completed(future_map), 1):
            s, y, q, status = future.result()
            if "DOWNLOADED" in status:
                downloaded += 1
                print(f"[{idx}/{len(targets)}] 📥 {s} {q}/{y}: {status}")
            elif "EXISTS" in status:
                already_exists += 1
            else:
                not_found += 1

            if idx % 100 == 0:
                print(f"--- Progress: {idx}/{len(targets)} | New: {downloaded} | Exists: {already_exists} | Missing: {not_found} ---")

    elapsed = time.time() - t0
    print("\n" + "=" * 65)
    print(f"[*] DOWNLOAD FINISHED IN {elapsed:.1f}s ({elapsed/60:.2f} mins)")
    print(f"[*] Newly Downloaded : {downloaded}")
    print(f"[*] Already Existed  : {already_exists}")
    print(f"[*] Not Available    : {not_found}")
    print(f"[*] Total Available  : {downloaded + already_exists}/{len(targets)} ({((downloaded+already_exists)/len(targets))*100:.1f}%)")
    print("=" * 65)


if __name__ == "__main__":
    main()
