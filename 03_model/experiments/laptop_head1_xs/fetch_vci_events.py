"""Tải lịch sự kiện doanh nghiệp (DIV = cổ tức tiền, ISS = phát hành: cổ phiếu thưởng/cổ tức CP/quyền mua/ESOP) từ Vietcap IQ.
Gọi thẳng URL (KHÔNG import vnstock), một client tuần tự, nghỉ giữa các request, lưu JSON thô từng mã.

python fetch_vci_events.py  ->  Seperate_task/data/vci_events/<TICKER>.json + events.parquet
"""
import json
import time
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq
import requests

TASK = Path(__file__).resolve().parent.parent
OUT = TASK / "data/vci_events"
URL = "https://iq.vietcap.com.vn/api/iq-insight-service/v1/events"
HDR = {"Referer": "https://trading.vietcap.com.vn/", "Origin": "https://trading.vietcap.com.vn", "User-Agent": "Mozilla/5.0"}


def fetch(s, ticker):
    rows, page = [], 0
    while True:
        r = s.get(URL, params={"ticker": ticker, "fromDate": "20190101", "toDate": "20261023", "eventCode": "DIV,ISS",
                               "page": page, "size": 100}, headers=HDR, timeout=60)
        r.raise_for_status()
        d = r.json()["data"]
        rows += d["content"]
        if d["last"]:
            return rows
        page += 1
        time.sleep(3)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tickers = sorted(pq.read_table(TASK.parent / "ready_to_train_v4_4.parquet", columns=["ticker"]).column(0).unique().to_pylist())
    s = requests.Session()
    for t in tickers:
        p = OUT / f"{t}.json"
        if p.exists():
            continue
        for attempt in range(3):
            try:
                rows = fetch(s, t)
                break
            except Exception as e:  # timeout / 418: chờ lâu hơn rồi thử lại
                print(t, "lỗi", e, flush=True)
                time.sleep(30 * (attempt + 1))
        else:
            continue
        p.write_text(json.dumps(rows, ensure_ascii=False))
        print(t, len(rows), flush=True)
        time.sleep(3)
    ev = pd.DataFrame([e for p in sorted(OUT.glob("*.json")) for e in json.loads(p.read_text())])
    ev.to_parquet(OUT / "events.parquet", index=False)
    print(ev.shape, ev.groupby("eventCode").size().to_dict())


if __name__ == "__main__":
    main()
