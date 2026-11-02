import requests
import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

s = requests.Session()
s.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
try:
    r = s.get('https://www.pvpower.vn/vi/tag/bao-cao-tai-chinh-10.htm', timeout=15)
    print('pvpower tag status:', r.status_code)
    for l in set(re.findall(r'href="([^"]+)"', r.text)):
        if any(k in l.lower() for k in ['2020', 'bctc', 'quy-3', 'q3', 'hop-nhat', '.pdf']):
            print('PVPower link:', l)
except Exception as e:
    print('Error:', e)
