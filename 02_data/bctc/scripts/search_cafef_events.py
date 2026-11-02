import requests
import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

s = requests.Session()
s.headers.update({
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
})

for p in range(1, 25):
    url = f'https://s.cafef.vn/Ajax/Events_RelatedNews_New.aspx?sym=POW&type=1&page={p}'
    r = s.get(url, timeout=10)
    matches = re.findall(r'href="([^"]+)"[^>]*title="([^"]+)"', r.text)
    for link, title in matches:
        if '2020' in title and ('báo cáo' in title.lower() or 'bctc' in title.lower() or 'tài chính' in title.lower() or 'quý 3' in title.lower()):
            print(f"{title} -> {link}")
