"""
Second-pass crawler for remaining missing BCTC quarters.
Uses Vietstock API doc list + aggressive URL variation attempts.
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
from typing import Optional, List, Tuple
from data_layout import ticker_directory

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST_ROOT = os.path.join(BASE_DIR, "BCTC_Theo_Ma")
RAW_PDF_DIR = os.path.join(BASE_DIR, "data", "raw", "pdf")

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Referer': 'https://finance.vietstock.vn/',
}

# Remaining missing after first pass
STILL_MISSING = [
    ('ACB', 2026, 'Q1'),
    ('BID', 2023, 'Q4'),
    ('BID', 2024, 'Q3'),
    ('CTG', 2025, 'Q3'),
    ('DGC', 2020, 'Q1'),
    ('FPT', 2020, 'Q2'),
    ('FRT', 2020, 'Q2'),
    ('FRT', 2021, 'Q1'),
    ('HDB', 2024, 'Q3'),
    ('HPG', 2021, 'Q1'),
    ('LPB', 2020, 'Q1'),
    ('LPB', 2020, 'Q2'),
    ('LPB', 2025, 'Q3'),
    ('LPB', 2025, 'Q4'),
    ('LPB', 2026, 'Q1'),
    ('MWG', 2020, 'Q4'),
    ('NKG', 2021, 'Q2'),
    ('PDR', 2020, 'Q3'),
    ('SBT', 2026, 'Q1'),
    ('SBT', 2026, 'Q2'),
    ('SHB', 2020, 'Q3'),
    ('SHB', 2020, 'Q4'),
    ('SHB', 2021, 'Q1'),
    ('SSI', 2025, 'Q4'),
    ('SSI', 2026, 'Q1'),
    ('SSI', 2026, 'Q2'),
    ('VCB', 2020, 'Q2'),
    ('VCI', 2025, 'Q4'),
    ('VCI', 2026, 'Q1'),
    ('VIB', 2020, 'Q1'),
    ('VIB', 2020, 'Q2'),
    ('VIB', 2024, 'Q3'),
    ('VJC', 2025, 'Q1'),
    ('VND', 2025, 'Q3'),
    ('VND', 2025, 'Q4'),
    ('VND', 2026, 'Q1'),
    ('VND', 2026, 'Q2'),
    ('VPB', 2025, 'Q3'),
    ('VPB', 2025, 'Q4'),
    ('VPB', 2026, 'Q1'),
]

def get_token(session, ticker):
    url = f'https://finance.vietstock.vn/{ticker}/tai-lieu-doanh-nghiep.htm'
    try:
        r = session.get(url, headers=HEADERS, timeout=10)
        match = re.search(r'name=__RequestVerificationToken\s+type=hidden\s+value=([^\s>]+)', r.text)
        return match.group(1) if match else None
    except:
        return None

def get_docs(session, ticker, token, page=1):
    post_headers = HEADERS.copy()
    post_headers['X-Requested-With'] = 'XMLHttpRequest'
    data = {'code': ticker, 'type': '1', 'page': str(page), 'pageSize': '200',
            '__RequestVerificationToken': token}
    try:
        r = session.post('https://finance.vietstock.vn/data/getdocument', data=data, headers=post_headers, timeout=15)
        if r.status_code == 200:
            return r.json()
    except:
        pass
    return []

def is_valid_pdf(content):
    return content and len(content) > 5000 and content.startswith(b'%PDF')

def save(content, ticker, year, quarter, data_root=DEST_ROOT):
    sha256 = hashlib.sha256(content).hexdigest()
    raw_dir = os.path.join(RAW_PDF_DIR, str(year), quarter, ticker.upper())
    os.makedirs(raw_dir, exist_ok=True)
    with open(os.path.join(raw_dir, f"{sha256}.pdf"), 'wb') as f:
        f.write(content)
    dest_dir = os.path.join(ticker_directory(ticker, data_root), f"{ticker.upper()}_raw")
    os.makedirs(dest_dir, exist_ok=True)
    dest_path = os.path.join(dest_dir, f"{ticker.upper()}_{quarter}_{year}.pdf")
    shutil.copy2(os.path.join(raw_dir, f"{sha256}.pdf"), dest_path)
    return dest_path

def try_download(session, urls):
    for url in urls:
        try:
            r = session.get(url, headers=HEADERS, timeout=20)
            if r.status_code == 200 and is_valid_pdf(r.content):
                return r.content, url
        except:
            pass
    return None, None

def generate_all_candidates(ticker, year, quarter):
    """Generate comprehensive URL list for a ticker/quarter."""
    q_num = quarter.replace('Q', '')
    sym = ticker.upper()
    urls = []
    
    for ex in ['HOSE', 'HNX', 'UPCOM']:
        base = f"https://static2.vietstock.vn/data/{ex}/{year}/BCTC/VN/QUY%20{q_num}"
        urls += [
            f"{base}/{sym}_Baocaotaichinh_Q{q_num}_{year}_Hopnhat.pdf",
            f"{base}/{sym}_BCTC_Q{q_num}_{year}_Hopnhat.pdf",
            f"{base}/{sym}_BCTC_Q{q_num}_{year}_HN.pdf",
            f"{base}/{sym}_Baocaotaichinh_Q{q_num}_{year}_HN.pdf",
            f"{base}/{sym}_Baocaotaichinh_Q{q_num}_{year}.pdf",
            f"{base}/{sym}_BCTC_Q{q_num}_{year}.pdf",
            f"{base}/{sym}_Baocaotaichinh_Q{q_num}_{year}_Congtyme.pdf",
            f"{base}/{sym}_BCTC_Q{q_num}_{year}_Congtyme.pdf",
            f"{base}/{sym}_Baocaotaichinh_Q{q_num}_{year}_Rieng.pdf",
        ]
    
    # CafeF
    urls += [
        f"https://cafef1.mediacdn.vn/download/{year}/{q_num}/{sym}_BCTC_Q{q_num}_{year}.pdf",
        f"https://cafef1.mediacdn.vn/download/{year}/{q_num}/{sym}_BCTC_Q{q_num}_{year}_HopNhat.pdf",
        f"https://cafef1.mediacdn.vn/download/{year}/{q_num}/{sym}_BCTC_Q{q_num}_{year}_Congtyme.pdf",
    ]
    
    return urls


def extract_urls_from_docs(docs, year, quarter):
    """Extract all PDF URLs from Vietstock doc list for given year/quarter."""
    q_num = quarter.replace('Q', '')
    found = []
    for doc in docs:
        url = doc.get('Url', '')
        if not url or '.zip' in url.lower():
            continue
        url_clean = url.split('?')[0]
        if not url_clean.lower().endswith('.pdf'):
            continue
        # Fix: encode spaces in URL
        url = url.replace(' ', '%20')
        # Check if related to our target year and quarter
        if str(year) in url and (f'Q{q_num}' in url.upper() or f'QUY%20{q_num}' in url.upper() or f'QUY {q_num}' in url.replace('%20', ' ').upper()):
            found.append(url)
    return found


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", default=DEST_ROOT,
                        help="Shared BCTC_Theo_Ma root containing PC_Bang, PC_Tuan, and Lap_Nam")
    data_root = parser.parse_args(argv).data_root
    session = requests.Session()
    adapter = requests.adapters.HTTPAdapter(max_retries=2)
    session.mount('https://', adapter)

    token_cache = {}
    doc_cache = {}

    ok = 0
    not_found = 0

    for idx, (ticker, year, quarter) in enumerate(STILL_MISSING, 1):
        dest_path = os.path.join(ticker_directory(ticker, data_root), f"{ticker.upper()}_raw", f"{ticker.upper()}_{quarter}_{year}.pdf")
        if os.path.exists(dest_path):
            print(f"[{idx}] {ticker} {quarter}/{year}: ALREADY EXISTS, skip")
            ok += 1
            continue

        print(f"\n[{idx}/{len(STILL_MISSING)}] {ticker} {quarter}/{year}:")

        # Get token + docs from Vietstock API
        if ticker not in token_cache:
            token = get_token(session, ticker)
            if token:
                token_cache[ticker] = token
                time.sleep(0.4)

        if ticker in token_cache and ticker not in doc_cache:
            docs = get_docs(session, ticker, token_cache[ticker], page=1)
            if docs and docs[0].get('TotalRow', 0) > 100:
                docs += get_docs(session, ticker, token_cache[ticker], page=2)
            doc_cache[ticker] = docs
            time.sleep(0.3)

        # Extract candidate URLs from Vietstock API response
        api_urls = extract_urls_from_docs(doc_cache.get(ticker, []), year, quarter)
        # Sort: consolidated first
        api_urls_sorted = sorted(api_urls, key=lambda u: (
            0 if 'HOPNHAT' in u.upper() or '_HN.' in u.upper() or '_HN?' in u.upper() else
            1 if 'CONGTYME' in u.upper() or 'RIENG' in u.upper() else 2
        ))

        # Generate brute-force candidates
        brute_urls = generate_all_candidates(ticker, year, quarter)

        # Try API URLs first, then brute-force
        all_urls = api_urls_sorted + brute_urls

        content, source_url = try_download(session, all_urls)
        if content:
            saved_path = save(content, ticker, year, quarter, data_root)
            print(f"  [OK] {len(content):,} bytes | {os.path.basename(saved_path)} | from {source_url}")
            ok += 1
        else:
            print(f"  [NOT_FOUND] No PDF available (tried {len(all_urls)} URLs)")
            not_found += 1

        time.sleep(0.2)

    print(f"\n{'='*55}")
    print(f"SECOND PASS COMPLETE: Downloaded={ok}, Not Found={not_found}")
    print(f"{'='*55}")


if __name__ == '__main__':
    main()
