"""
Bulk downloader for missing BCTC PDFs across assigned tickers.
Queries Vietstock Document API, matches missing pointer files (< 1000 bytes)
and downloads the official consolidated financial statement PDFs.
"""

import os
import re
import time
import requests

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Referer': 'https://finance.vietstock.vn/',
}

def parse_quarter_year(title, url):
    t_lower = title.lower()
    u_lower = url.lower()
    
    # Year detection (2026 down to 2020)
    year = None
    for y in range(2026, 2019, -1):
        if str(y) in t_lower or str(y) in u_lower:
            year = y
            break
    if not year:
        return None, None, False, False

    # Quarter detection
    quarter = None
    if any(k in t_lower for k in ['quý 1', 'quy 1']) or any(k in u_lower for k in ['q1', 'quy%201', 'quy 1']):
        quarter = 1
    elif any(k in t_lower for k in ['quý 2', 'quy 2', '6 tháng', 'bán niên', 'soát xét 6']) or any(k in u_lower for k in ['q2', 'quy%202', 'quy 2', '6t', 'bannien', 'ban_nien', 'soatxet']):
        quarter = 2
    elif any(k in t_lower for k in ['quý 3', 'quy 3', '9 tháng']) or any(k in u_lower for k in ['q3', 'quy%203', 'quy 3', '9t']):
        quarter = 3
    elif any(k in t_lower for k in ['quý 4', 'quy 4', 'kiểm toán', 'cả năm']) or any(k in u_lower for k in ['q4', 'quy%204', 'quy 4', '/nam/', 'kiemtoan']):
        quarter = 4

    is_hn = any(k in t_lower for k in ['hợp nhất', 'hop nhat']) or any(k in u_lower for k in ['hopnhat', 'hn', 'consolidated'])
    is_me = any(k in t_lower for k in ['công ty mẹ', 'cong ty me']) or 'congtyme' in u_lower

    return quarter, year, is_hn, is_me

def download_missing_for_ticker(ticker, data_root='BCTC_Theo_Ma/PC_Tuan', max_pages=8):
    raw_dir = os.path.join(data_root, ticker, f'{ticker}_raw')
    if not os.path.exists(raw_dir):
        print(f"Directory {raw_dir} does not exist!")
        return 0, 0
    
    missing_files = []
    for f in sorted(os.listdir(raw_dir)):
        p = os.path.join(raw_dir, f)
        if f.endswith('.pdf') and os.path.getsize(p) < 1000:
            missing_files.append(f)
            
    if not missing_files:
        print(f"[{ticker}] All PDFs are already full sized! No missing files.")
        return 0, 0
        
    print(f"\n=======================================================")
    print(f"[*] Processing {ticker}: {len(missing_files)} missing pointer files")
    print(f"=======================================================")
    
    session = requests.Session()
    session.headers.update(HEADERS)
    
    # 1. Get Verification Token
    token_url = f'https://finance.vietstock.vn/{ticker}/tai-lieu.htm'
    r = session.get(token_url, timeout=15)
    m = re.search(r'name=[\'"]?__RequestVerificationToken[\'"]?\s+type=[\'"]?hidden[\'"]?\s+value=[\'"]?([^\s>"\']+)', r.text)
    token = m.group(1) if m else None
    if not token:
        print(f"[{ticker}] Failed to extract CSRF token from Vietstock!")
        return 0, len(missing_files)
        
    # 2. Fetch document listings
    post_url = 'https://finance.vietstock.vn/data/getdocument'
    found_map = {}
    for page in range(1, max_pages + 1):
        payload = {
            'code': ticker,
            'type': 1,
            'page': page,
            'pageSize': 50,
            '__RequestVerificationToken': token
        }
        res = session.post(post_url, data=payload, timeout=15)
        if res.status_code != 200:
            continue
        docs = res.json()
        if not docs:
            break
        for d in docs:
            u = d.get('Url', '')
            t = d.get('Title', '')
            q, y, is_hn, is_me = parse_quarter_year(t, u)
            if q and y:
                key = (q, y)
                if key not in found_map:
                    found_map[key] = []
                found_map[key].append((is_hn, is_me, u, t))
                
    # 3. Match and download
    downloaded = 0
    for target in missing_files:
        m = re.match(rf'{ticker}_Q([1-4])_(\d{{4}})\.pdf', target)
        if not m:
            continue
        q, y = int(m.group(1)), int(m.group(2))
        candidates = found_map.get((q, y), [])
        if not candidates:
            print(f"  [-] {target}: Not found in Vietstock catalog")
            continue
            
        pdf_cands = [c for c in candidates if '.pdf' in c[2].lower()]
        if not pdf_cands:
            pdf_cands = candidates
            
        hn_cands = [c for c in pdf_cands if c[0] and not c[1]]
        if not hn_cands:
            hn_cands = [c for c in pdf_cands if not c[1]]
        if not hn_cands:
            hn_cands = pdf_cands
            
        best = hn_cands[0]
        dl_url = best[2].split('?')[0].replace(' ', '%20')
        dest = os.path.join(raw_dir, target)
        
        print(f"  [>] Downloading {target} <- {best[3].strip()}")
        try:
            resp = session.get(best[2], timeout=35)
            if resp.content.startswith(b'%PDF') and len(resp.content) > 5000:
                with open(dest, 'wb') as fp:
                    fp.write(resp.content)
                downloaded += 1
                print(f"      [OK] Saved {target} ({len(resp.content):,} bytes)")
            else:
                print(f"      [WARN] Invalid PDF content ({len(resp.content)} bytes)")
        except Exception as e:
            print(f"      [ERROR] Download failed: {e}")
            
        time.sleep(0.5)
        
    print(f"[*] Completed {ticker}: {downloaded}/{len(missing_files)} downloaded.")
    return downloaded, len(missing_files)

def main():
    tickers = ['POW', 'PVD', 'GMD', 'HAH', 'SSI', 'VND', 'VCI']
    total_dl = 0
    total_missing = 0
    for t in tickers:
        dl, miss = download_missing_for_ticker(t)
        total_dl += dl
        total_missing += miss
    print(f"\n=======================================================")
    print(f"[SUMMARY] Total downloaded: {total_dl}/{total_missing} files.")
    print(f"=======================================================")

if __name__ == '__main__':
    main()
