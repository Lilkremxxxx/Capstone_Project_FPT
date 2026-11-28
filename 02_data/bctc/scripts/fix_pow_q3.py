import os
import sys
sys.stdout.reconfigure(encoding='utf-8')
import re
import requests
import fitz

s = requests.Session()
s.headers.update({
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Referer': 'https://finance.vietstock.vn/'
})

r = s.get('https://finance.vietstock.vn/POW/tai-lieu.htm', timeout=15)
m = re.search(r'name=[\'"]?__RequestVerificationToken[\'"]?\s+type=[\'"]?hidden[\'"]?\s+value=[\'"]?([^\s>"\']+)', r.text)
token = m.group(1) if m else None
target_url = None  # first Q3/2020 financial statement found below

for page in range(1, 8):
    res = s.post('https://finance.vietstock.vn/data/getdocument', data={'code': 'POW', 'type': 1, 'page': page, 'pageSize': 50, '__RequestVerificationToken': token}, timeout=15)
    for d in res.json():
        t = d.get('Title', '')
        u = d.get('Url', '')
        if '2020' in t and ('bctc' in t.lower() or 'tài chính' in t.lower()):
            print(f'{t} -> {u}')
            if target_url is None and ('quý 3' in t.lower() or 'q3' in t.lower()):
                target_url = u

if target_url:
    print('Downloading from:', target_url)
    resp = s.get(target_url, stream=True, timeout=30)
    out_path = 'BCTC_Theo_Ma/PC_Tuan/POW/POW_raw/POW_Q3_2020_new.pdf'
    with open(out_path, 'wb') as f:
        for chunk in resp.iter_content(chunk_size=65536):
            if chunk:
                f.write(chunk)
    
    doc = fitz.open(out_path)
    print(f'Downloaded {os.path.getsize(out_path)} bytes, pages: {len(doc)}')
else:
    print('Target not found on Vietstock!')
