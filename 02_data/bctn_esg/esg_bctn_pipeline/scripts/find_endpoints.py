import sys
sys.stdout.reconfigure(encoding='utf-8')
import requests
import re

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36',
    'Referer': 'https://finance.vietstock.vn/',
    'X-Requested-With': 'XMLHttpRequest'
}

# Test Vietstock AJAX document call
s = requests.Session()
s.headers.update(headers)
r0 = s.get('https://finance.vietstock.vn/ACB/tai-lieu-cong-bo.htm', timeout=10)

# Check tokens
req_token = ''
m = re.search(r'__RequestVerificationToken["\']\s*value=["\']([^"\']+)["\']', r0.text)
if m:
    req_token = m.group(1)
print('Token found:', bool(req_token))

# Try common Vietstock AJAX endpoints
for ep in [
    'https://finance.vietstock.vn/data/DataTaiLieuCongBo',
    'https://finance.vietstock.vn/data/getdocuments',
    'https://finance.vietstock.vn/data/tai-lieu-cong-bo',
    'https://finance.vietstock.vn/data/GetTaiLieuCongBo'
]:
    payload = {
        'code': 'ACB',
        'type': '4', # 4 usually BCTN
        'page': '1',
        'pageSize': '20',
        '__RequestVerificationToken': req_token
    }
    try:
        res = s.post(ep, data=payload, timeout=5)
        print(f'{ep}: {res.status_code}, len={len(res.text)}')
        if res.status_code == 200 and len(res.text) > 100:
            print('  Preview:', res.text[:200])
    except Exception as e:
        print(f'{ep}: error {e}')
