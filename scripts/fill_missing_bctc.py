"""
Enhanced crawler using Vietstock Document API to find and download missing BCTC quarters.

Strategy:
1. For each missing (ticker, year, quarter), query Vietstock's document API to get actual document URLs
2. Download consolidated (Hopnhat) PDFs, falling back to parent company (Congtyme)
3. Skip ZIP files (cannot be processed directly)
4. Save to data/raw/pdf/{year}/{quarter}/{ticker}/{sha256}.pdf
5. Copy to BCTC_Theo_Ma/{ticker}/{ticker}_raw/{ticker}_{quarter}_{year}.pdf
"""
import sys
import argparse
import os
import re
import json
import hashlib
import shutil
import time
import requests
from typing import Optional, Tuple, List
from data_layout import ticker_directory

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST_ROOT = os.path.join(BASE_DIR, "BCTC_Theo_Ma")
RAW_PDF_DIR = os.path.join(BASE_DIR, "data", "raw", "pdf")

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Referer': 'https://finance.vietstock.vn/',
}

# Exchange mapping for all 48 tickers
TICKER_EXCHANGE = {}

def load_universe():
    local_path = os.path.join(BASE_DIR, "universe_part1.json")
    if os.path.exists(local_path):
        universe_path = local_path
    else:
        universe_path = r"D:\Learning\FPT\Semester 9\AI Capstone\Stock_universe.json"
    with open(universe_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    exchange_map = {}
    for cat_data in data.get('categories', {}).values():
        ex = cat_data.get('exchange', 'HOSE')
        for s in cat_data.get('symbols', []):
            exchange_map[s] = ex
    # Ensure SHB, LPB, ACB, STB, VIB are HNX/HOSE as needed
    # All listed as HOSE in universe JSON, but some are actually HNX
    # ACB is HOSE
    # We'll rely on Vietstock API URL which handles exchange internally
    return data.get('symbols_list', []), exchange_map

def get_vietstock_token(session: requests.Session, ticker: str) -> Optional[str]:
    """Get CSRF token from Vietstock document page."""
    url = f'https://finance.vietstock.vn/{ticker}/tai-lieu-doanh-nghiep.htm'
    try:
        r = session.get(url, headers=HEADERS, timeout=10)
        match = re.search(r'name=__RequestVerificationToken\s+type=hidden\s+value=([^\s>]+)', r.text)
        if not match:
            match = re.search(r'__RequestVerificationToken[^>]+value=["\']?([^"\'>\s]+)', r.text)
        return match.group(1) if match else None
    except Exception as e:
        print(f"  [WARN] Failed to get token for {ticker}: {e}")
        return None

def query_vietstock_documents(session: requests.Session, ticker: str, token: str, page: int = 1) -> List[dict]:
    """Query Vietstock API for all BCTC documents of a ticker."""
    post_headers = HEADERS.copy()
    post_headers['X-Requested-With'] = 'XMLHttpRequest'
    data = {
        'code': ticker,
        'type': '1',
        'page': str(page),
        'pageSize': '100',
        '__RequestVerificationToken': token
    }
    try:
        r = session.post('https://finance.vietstock.vn/data/getdocument', data=data, headers=post_headers, timeout=15)
        if r.status_code == 200:
            return r.json()
    except Exception as e:
        print(f"  [WARN] API error for {ticker}: {e}")
    return []

def find_bctc_url(docs: List[dict], year: int, quarter: str) -> Optional[str]:
    """From Vietstock doc list, find the best consolidated BCTC URL for given year/quarter."""
    q_num = quarter.replace('Q', '')
    # Priority: Hopnhat (consolidated) > Congtyme (parent), PDF only (skip .zip)
    patterns_priority = [
        # Quarterly consolidated
        [f'Q{q_num}', str(year), 'Hopnhat', '.pdf'],
        [f'Q{q_num}', str(year), 'HN', '.pdf'],
        [f'Q{q_num}', str(year), '.pdf'],  # any quarterly PDF
        # Consolidated (parent if no consolidated available)
        [f'Q{q_num}', str(year), 'Congtyme', '.pdf'],
        [f'Q{q_num}', str(year), 'Rieng', '.pdf'],
    ]

    candidates = {}
    for doc in docs:
        url = doc.get('Url', '')
        title = doc.get('Title', '')
        # Skip ZIP files
        if '.zip' in url.lower():
            continue
        # Must be a PDF
        if not url.lower().endswith('.pdf') and '?ver=' not in url:
            if not url.lower().split('?')[0].endswith('.pdf'):
                continue

        url_upper = url.upper()
        quy_str = f'QUY%20{q_num}' if f'QUY%20{q_num}' in url.upper() else f'QUY {q_num}'
        # Check it's for the right year and quarter
        if str(year) not in url or (f'QUY%20{q_num}' not in url_upper and f'QUY {q_num}' not in url_upper and f'Q{q_num}_{year}' not in url_upper):
            continue
        # Classify
        if 'HOPNHAT' in url_upper or '_HN.' in url_upper or '_HN?' in url_upper:
            candidates['consolidated'] = url
        elif 'CONGTYME' in url_upper or 'RIENG' in url_upper:
            candidates.setdefault('parent', url)
        else:
            candidates.setdefault('generic', url)

    return (candidates.get('consolidated')
            or candidates.get('generic')
            or candidates.get('parent'))

def is_valid_pdf(content: bytes) -> bool:
    return content and len(content) > 5000 and content.startswith(b'%PDF')

def download_and_save(url: str, ticker: str, year: int, quarter: str, session: requests.Session,
                      data_root: str = DEST_ROOT) -> Tuple[bool, str]:
    """Download PDF from URL and save to raw + BCTC_Theo_Ma."""
    # Clean URL (remove ver params for download)
    clean_url = url.split('?')[0].replace('QUY ', 'QUY%20')
    try:
        r = session.get(url, headers=HEADERS, timeout=30)
        if r.status_code != 200:
            return False, f"HTTP {r.status_code}"
        content = r.content
        if not is_valid_pdf(content):
            return False, f"Invalid PDF ({len(content)} bytes)"

        sha256 = hashlib.sha256(content).hexdigest()

        # Save to raw/pdf
        raw_dir = os.path.join(RAW_PDF_DIR, str(year), quarter, ticker.upper())
        os.makedirs(raw_dir, exist_ok=True)
        raw_path = os.path.join(raw_dir, f"{sha256}.pdf")
        with open(raw_path, 'wb') as f:
            f.write(content)

        # Copy to BCTC_Theo_Ma
        dest_dir = os.path.join(ticker_directory(ticker, data_root), f"{ticker.upper()}_raw")
        os.makedirs(dest_dir, exist_ok=True)
        dest_filename = f"{ticker.upper()}_{quarter}_{year}.pdf"
        dest_path = os.path.join(dest_dir, dest_filename)
        shutil.copy2(raw_path, dest_path)

        return True, f"OK ({len(content):,} bytes) -> {dest_filename}"
    except Exception as e:
        return False, str(e)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", default=DEST_ROOT,
                        help="Shared BCTC_Theo_Ma root containing PC_Bang, PC_Tuan, and Lap_Nam")
    args = parser.parse_args(argv)
    symbols, exchange_map = load_universe()
    print(f"Universe: {len(symbols)} tickers")

    # Build missing list from audit
    BCTC_THEO_MA = args.data_root
    all_quarters = []
    for y in range(2020, 2026):
        for q in ['Q1', 'Q2', 'Q3', 'Q4']:
            all_quarters.append((y, q))
    for q in ['Q1', 'Q2']:
        all_quarters.append((2026, q))

    missing_targets = []
    for ticker in symbols:
        folder = os.path.join(ticker_directory(ticker, BCTC_THEO_MA), f"{ticker}_raw")
        if not os.path.isdir(folder):
            os.makedirs(folder, exist_ok=True)
        existing_pdfs = {f for f in os.listdir(folder) if f.endswith('.pdf')}
        for (y, q) in all_quarters:
            expected = f"{ticker}_{q}_{y}.pdf"
            if expected not in existing_pdfs:
                missing_targets.append((ticker, y, q))

    print(f"\nTotal missing targets: {len(missing_targets)}")

    session = requests.Session()
    adapter = requests.adapters.HTTPAdapter(pool_connections=10, pool_maxsize=10, max_retries=2)
    session.mount('https://', adapter)

    # Cache tokens per ticker
    token_cache = {}
    doc_cache = {}

    downloaded = 0
    not_found = 0
    skipped_zip = 0
    errors = 0

    for idx, (ticker, year, quarter) in enumerate(missing_targets, 1):
        print(f"\n[{idx}/{len(missing_targets)}] {ticker} {quarter}/{year}:")

        # Get or refresh token
        if ticker not in token_cache:
            print(f"  Getting Vietstock token for {ticker}...")
            token = get_vietstock_token(session, ticker)
            if not token:
                print(f"  [SKIP] No token")
                errors += 1
                continue
            token_cache[ticker] = token
            time.sleep(0.5)

        # Get document list
        if ticker not in doc_cache:
            print(f"  Fetching document list for {ticker}...")
            docs = query_vietstock_documents(session, ticker, token_cache[ticker], page=1)
            # Also get page 2 if needed (TotalRow > 100)
            if docs and docs[0].get('TotalRow', 0) > 100:
                docs2 = query_vietstock_documents(session, ticker, token_cache[ticker], page=2)
                docs.extend(docs2)
            doc_cache[ticker] = docs
            time.sleep(0.3)

        docs = doc_cache.get(ticker, [])
        if not docs:
            print(f"  [WARN] No docs from Vietstock for {ticker}")
            not_found += 1
            continue

        # Find URL
        url = find_bctc_url(docs, year, quarter)
        if not url:
            # Try alternate candidate URLs directly
            print(f"  [MISS] Not found in Vietstock API, trying direct URLs...")
            # Use download_universe_bctc.py style
            q_num = quarter.replace('Q', '')
            exchanges_try = ['HOSE', 'HNX', 'UPCOM']
            found_direct = False
            for ex in exchanges_try:
                direct_urls = [
                    f"https://static2.vietstock.vn/data/{ex}/{year}/BCTC/VN/QUY%20{q_num}/{ticker}_Baocaotaichinh_Q{q_num}_{year}_Hopnhat.pdf",
                    f"https://static2.vietstock.vn/data/{ex}/{year}/BCTC/VN/QUY%20{q_num}/{ticker}_BCTC_Q{q_num}_{year}_Hopnhat.pdf",
                    f"https://static2.vietstock.vn/data/{ex}/{year}/BCTC/VN/QUY%20{q_num}/{ticker}_BCTC_Q{q_num}_{year}.pdf",
                    f"https://cafef1.mediacdn.vn/download/{year}/{q_num}/{ticker}_BCTC_Q{q_num}_{year}.pdf",
                    f"https://cafef1.mediacdn.vn/download/{year}/{q_num}/{ticker}_BCTC_Q{q_num}_{year}_HopNhat.pdf",
                ]
                for du in direct_urls:
                    try:
                        check = session.head(du, headers=HEADERS, timeout=5)
                        if check.status_code == 200:
                            url = du
                            found_direct = True
                            break
                    except Exception:
                        pass
                if found_direct:
                    break

            if not url:
                print(f"  [NOT_FOUND] No PDF found for {ticker} {quarter}/{year}")
                not_found += 1
                continue

        # Check if URL is a ZIP
        if '.zip' in url.lower():
            print(f"  [ZIP] URL is ZIP (not supported): {url}")
            skipped_zip += 1
            continue

        # Download
        success, msg = download_and_save(url, ticker, year, quarter, session, BCTC_THEO_MA)
        if success:
            print(f"  [OK] {msg}")
            downloaded += 1
        else:
            print(f"  [FAIL] {msg} | URL: {url}")
            errors += 1

        time.sleep(0.2)

    print("\n" + "="*60)
    print(f"DOWNLOAD COMPLETE")
    print(f"  Downloaded: {downloaded}")
    print(f"  Not Found:  {not_found}")
    print(f"  ZIP Skip:   {skipped_zip}")
    print(f"  Errors:     {errors}")
    print("="*60)


if __name__ == '__main__':
    main()
