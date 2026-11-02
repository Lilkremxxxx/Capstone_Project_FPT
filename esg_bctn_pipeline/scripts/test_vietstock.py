import sys
sys.stdout.reconfigure(encoding='utf-8')
import requests
from bs4 import BeautifulSoup

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
}

for ticker in ['ACB', 'HPG', 'VNM', 'FPT', 'MBB']:
    url = f'https://finance.vietstock.vn/{ticker}/tai-lieu-cong-bo.htm'
    try:
        r = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(r.text, 'html.parser')
        links = []
        for a in soup.find_all('a', href=True):
            href = a['href']
            txt = a.get_text(strip=True)
            if '.pdf' in href.lower() or 'báo cáo' in txt.lower() or 'bctn' in txt.lower() or 'thường niên' in txt.lower():
                links.append((txt, href))
        print(f'{ticker}: Found {len(links)} links:')
        for t, h in links[:5]:
            print(f'   [{t}] -> {h}')
    except Exception as e:
        print(f'{ticker}: error {e}')
