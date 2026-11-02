"""Nguồn 2: SSI iBoard — dùng để đối chiếu chéo với Vietcap."""
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd

from pipeline import io as pio

from . import common


def fetch_range(sess, cfg, sym, start, end):
    """Mọi phiên của mã trong [start, end] (DataFrame, đúng định dạng cache). Kiểm tra số dòng với paging.total."""
    s = cfg["fetch"]["ssi"]
    params = dict(symbol=sym, pageSize=s["page_size"], fromDate=start.strftime("%d/%m/%Y"),
                  toDate=end.strftime("%d/%m/%Y"))
    rows, page, total = [], 1, None
    while total is None or len(rows) < total:
        r = common.get_response(sess, s["url"], {**params, "page": page}, cfg)
        j = {} if r is None else r.json()
        data = j.get("data") or []
        total = (j.get("paging") or {}).get("total", 0) if total is None else total
        if not data:
            break
        rows += data
        page += 1
        time.sleep(cfg["fetch"]["http"]["sleep_between_pages"])
    if len(rows) != total:
        raise RuntimeError(f"{sym}: nhận {len(rows)}/{total} dòng")
    df = pd.DataFrame(rows).drop_duplicates()  # SSI có ngày bị lặp y hệt
    if len(df) and df["tradingDate"].duplicated().any():
        raise RuntimeError(f"{sym}: có ngày trùng nhưng dữ liệu khác nhau")
    return df


def fetch_symbol(sym, cfg, sess):
    p = os.path.join(pio.path(cfg, "raw_ssi"), f"{sym}.csv")
    if os.path.exists(p):
        return sym, -1
    start, end = common.date_range(cfg)
    df = fetch_range(sess, cfg, sym, start, end)
    common.write_atomic(p, lambda tmp: df.to_csv(tmp, index=False))
    return sym, len(df)


def download(cfg, syms):
    os.makedirs(pio.path(cfg, "raw_ssi"), exist_ok=True)
    sess = common.session(cfg, "ssi")
    failed = []
    with ThreadPoolExecutor(cfg["fetch"]["http"]["workers"]) as ex:
        futs = {ex.submit(fetch_symbol, s, cfg, sess): s for s in syms}
        for i, f in enumerate(as_completed(futs), 1):
            try:
                sym, n = f.result()
                print(f"[ssi] {i}/{len(syms)} {sym} {'cache' if n < 0 else n}", flush=True)
            except Exception as e:  # noqa: BLE001
                failed.append(futs[f])
                print("[ssi] LỖI", e, flush=True)
    return failed
