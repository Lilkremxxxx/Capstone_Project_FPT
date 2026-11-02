import requests
import json

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36',
    'Referer': 'https://s.cafef.vn/',
    'X-Requested-With': 'XMLHttpRequest',
    'Accept': 'application/json, text/javascript, */*; q=0.01'
}

for ticker in ['ACB', 'VCB', 'VNM', 'HPG', 'FPT']:
    url = f'https://s.cafef.vn/Ajax/BaoCaoTaiChinh.aspx?sym={ticker}&type=1&year=2023'
    try:
        r = requests.get(url, headers=headers, timeout=5)
        print(f'{ticker}: status={r.status_code}, len={len(r.text)}')
        if r.text.strip().startswith('['):
            items = json.loads(r.text)
            print(f'  Found {len(items)} items')
            for it in items[:3]:
                print('   -', it.get('Title'), it.get('Url'))
        else:
            print(f'  Response preview: {r.text[:100]}')
    except Exception as e:
        print(f'{ticker}: error {e}')
