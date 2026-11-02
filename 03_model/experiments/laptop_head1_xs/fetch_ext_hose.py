"""Tải lịch sử giá ngày (Vietcap IQ price-history, như finstar/ohlcv/datafetch/vietcap.py) cho mọi mã HOSE + mã đã huỷ
niêm yết (NHAT_KY_LAPTOP.md §15). Gọi thẳng URL (KHÔNG import vnstock), một client tuần tự, nghỉ giữa request;
HTTP 403/418/429 -> chờ 120 s, lặp lại 3 lần thì dừng hẳn. Cache mỗi mã một file, chạy lại thì bỏ qua mã đã có.

python fetch_ext_hose.py  ->  Seperate_task/data/ext_hose/raw/<SYM>.json
"""
import json
import sys
import time
from pathlib import Path

import requests

DATA = Path(__file__).resolve().parent.parent / "data/ext_hose"
URL = "https://iq.vietcap.com.vn/api/iq-insight-service/v1/company/{sym}/price-history"
HDR = {"Origin": "https://trading.vietcap.com.vn", "Referer": "https://trading.vietcap.com.vn/", "Accept": "application/json",
       "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0 Safari/537.36"}
START, END, SLEEP = "20200101", "20250731", 1.5
BASE48 = set(json.loads((Path(__file__).resolve().parents[1] / "data/ext_hose/base48.json").read_text()))


def get(s, url, params):
    blocked = 0
    for attempt in range(8):
        try:
            r = s.get(url, params=params, timeout=60)
        except requests.RequestException as e:
            print("  lỗi mạng", e, flush=True)
            time.sleep(10 * (attempt + 1))
            continue
        if r.status_code in (403, 418, 429):
            blocked += 1
            print(f"  HTTP {r.status_code}, chờ 120 s ({blocked}/3)", flush=True)
            if blocked >= 3:
                sys.exit("bị chặn liên tục, dừng")
            time.sleep(120)
            continue
        if r.status_code in (400, 404):
            return None
        if r.status_code == 200:
            return r.json()
        time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"không lấy được {url}")


def main():
    syms = json.loads((DATA / "symbols_all.json").read_text())
    todo = sorted({x["symbol"] for x in syms if x["type"] == "STOCK" and x["board"] in ("HSX", "DELISTED")} - BASE48)
    out = DATA / "raw"
    out.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.headers.update(HDR)
    print(f"{len(todo)} mã", flush=True)
    for i, sym in enumerate(todo, 1):
        p = out / f"{sym}.json"
        if p.exists():
            continue
        rows, page, pages = [], 0, 1
        while page < pages:
            d = get(s, URL.format(sym=sym), {"timeFrame": "ONE_DAY", "fromDate": START, "toDate": END, "size": 1000, "page": page})
            data = ((d or {}).get("data") or {})
            rows += data.get("content") or []
            pages = data.get("totalPages") or 0
            page += 1
            time.sleep(SLEEP)
        p.write_text(json.dumps(rows, ensure_ascii=False))
        if i % 25 == 0 or i == len(todo):
            print(f"{i}/{len(todo)} {sym} {len(rows)}", flush=True)


if __name__ == "__main__":
    main()
