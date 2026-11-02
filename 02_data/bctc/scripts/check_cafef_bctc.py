import requests
import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

s = requests.Session()
s.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})

r = s.get('https://s.cafef.vn/hose/POW-tong-cong-ty-dien-luc-dau-khi-viet-nam-ctcp.chn', timeout=15)
print('status:', r.status_code)
links = set(re.findall(r'href="([^"]+)"', r.text))
for l in sorted(links):
    if any(k in l.lower() for k in ['2020', '.pdf', 'bctc', 'download', 'upload', 'tailieu']):
        print(l)
