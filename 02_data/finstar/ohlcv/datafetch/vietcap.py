"""Nguồn 1: Vietcap IQ (nguồn VCI mà vnstock dùng) — giá gốc/điều chỉnh, tham chiếu/trần/sàn, khớp lệnh,
thỏa thuận, khối ngoại, sổ lệnh."""
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import pandas as pd

from pipeline import io as pio

from . import common

# Tên trường API -> tên cột
COLS = {
    "tradingDate": "Ngay", "ticker": "stock_id",
    "openPrice": "open", "highestPrice": "high", "lowestPrice": "low", "closePrice": "close",
    "openPriceAdjusted": "adj_open", "highestPriceAdjusted": "adj_high", "lowestPriceAdjusted": "adj_low",
    "closePriceAdjusted": "adj_close", "totalMatchVolume": "volume", "priceChange": "thaydoi",
    "percentPriceChange": "pct_change", "referencePrice": "ref_price", "ceilingPrice": "ceiling_price",
    "floorPrice": "floor_price", "foreignBuyVolumeTotal": "foreign_buy_vol",
    "foreignSellVolumeTotal": "foreign_sell_vol", "totalMatchValue": "matched_value",
    "averagePrice": "avg_price", "averagePriceAdjusted": "adj_avg_price", "referencePriceAdjusted": "adj_ref_price",
    "priceChangeAdjusted": "adj_thaydoi", "totalDealVolume": "deal_volume", "totalDealValue": "deal_value",
    "totalVolume": "total_volume", "totalValue": "total_value", "foreignBuyValueTotal": "foreign_buy_val",
    "foreignSellValueTotal": "foreign_sell_val", "foreignNetVolumeTotal": "foreign_net_vol",
    "foreignNetValueTotal": "foreign_net_val", "foreignBuyVolumeMatched": "foreign_buy_vol_matched",
    "foreignSellVolumeMatched": "foreign_sell_vol_matched", "foreignBuyVolumeDeal": "foreign_buy_vol_deal",
    "foreignSellVolumeDeal": "foreign_sell_vol_deal", "foreignTotalRoom": "foreign_total_room",
    "foreignCurrentRoom": "foreign_current_room", "foreignOwned": "foreign_owned_shares",
    "foreignOwnedPercentage": "foreign_owned_pct", "foreignRoomPercentage": "foreign_room_limit_pct",
    "totalBuyTrade": "buy_order_count", "totalBuyTradeVolume": "buy_order_vol",
    "totalSellTrade": "sell_order_count", "totalSellTradeVolume": "sell_order_vol",
    "totalBuyUnmatchedVolume": "buy_unmatched_vol", "totalSellUnmatchedVolume": "sell_unmatched_vol",
    "totalShares": "shares_outstanding", "marketCap": "market_cap",
}
MAIN = ["Ngay", "stock_id", "open", "high", "low", "close", "adj_open", "adj_high", "adj_low", "adj_close",
        "volume", "return", "log_return", "thaydoi", "ref_price", "ceiling_price", "floor_price",
        "foreign_buy_vol", "foreign_sell_vol", "matched_value"]


def fetch_range(sess, cfg, sym, start, end):
    """Mọi phiên của mã trong [start, end]. Trả (rows, raws): raws là JSON gốc từng trang (để lưu snapshot).
    Kiểm tra số dòng nhận được với totalElements để không ghi cache cắt cụt."""
    v = cfg["fetch"]["vietcap"]
    params = {"timeFrame": v["time_frame"], "fromDate": start.strftime("%Y%m%d"),
              "toDate": end.strftime("%Y%m%d"), "size": v["page_size"]}
    url = v["url"].format(symbol=sym)
    rows, raws, page, pages, total = [], [], 0, 1, None
    while page < pages:
        r = common.get_response(sess, url, {**params, "page": page}, cfg)
        if r is None:
            if page == 0:  # mã không có dữ liệu
                return [], []
            raise RuntimeError(f"{sym}: trang {page} trả 400/404 giữa chừng")
        raws.append(r.content)
        data = (r.json() or {}).get("data") or {}
        rows += data.get("content") or []
        pages = data.get("totalPages") or 0
        total = data.get("totalElements") if total is None else total
        page += 1
        time.sleep(cfg["fetch"]["http"]["sleep_between_pages"])
    if total is not None and len(rows) != total:
        raise RuntimeError(f"{sym}: nhận {len(rows)}/{total} phiên")
    return rows, raws


def fetch_symbol(sym, cfg, sess):
    p = os.path.join(pio.path(cfg, "raw_vietcap"), f"{sym}.csv")
    if os.path.exists(p):
        return sym, -1
    start, end = common.date_range(cfg)
    rows, _ = fetch_range(sess, cfg, sym, start, end)
    common.write_atomic(p, lambda tmp: pd.DataFrame(rows).to_csv(tmp, index=False))
    return sym, len(rows)


def download(cfg, syms):
    os.makedirs(pio.path(cfg, "raw_vietcap"), exist_ok=True)
    sess = common.session(cfg, "vietcap")
    failed = []
    with ThreadPoolExecutor(cfg["fetch"]["http"]["workers"]) as ex:
        futs = {ex.submit(fetch_symbol, s, cfg, sess): s for s in syms}
        for i, f in enumerate(as_completed(futs), 1):
            try:
                sym, n = f.result()
                print(f"[vietcap] {i}/{len(syms)} {sym} {'cache' if n < 0 else n}", flush=True)
            except Exception as e:  # noqa: BLE001
                failed.append(futs[f])
                print("[vietcap] LỖI", e, flush=True)
    return failed


def build(cfg, symbols):
    """Gộp cache từng mã -> data/interim/ohlcv_vietcap.csv"""
    frames = []
    for sym in symbols["symbol"]:
        p = os.path.join(pio.path(cfg, "raw_vietcap"), f"{sym}.csv")
        if os.path.exists(p) and os.path.getsize(p) > 5:
            frames.append(pd.read_csv(p))
    raw = pd.concat(frames, ignore_index=True)
    df = raw[[c for c in COLS if c in raw.columns]].rename(columns=COLS)
    df["Ngay"] = pd.to_datetime(df["Ngay"], format="ISO8601").dt.date
    df = df.drop_duplicates(["stock_id", "Ngay"]).sort_values(["stock_id", "Ngay"]).reset_index(drop=True)
    prev = df.groupby("stock_id")["adj_close"].shift(1)
    df["return"] = df["adj_close"] / prev - 1
    df["log_return"] = np.log(df["adj_close"] / prev)
    meta = symbols.set_index("symbol")
    df["exchange"] = df["stock_id"].map(meta["exchange"])
    df["sec_type"] = df["stock_id"].map(meta["type"])
    df = df[MAIN + [c for c in df.columns if c not in MAIN]]
    out = pio.path(cfg, "vietcap_csv")
    common.write_atomic(out, lambda tmp: df.to_csv(tmp, sep=";", index=False, encoding="utf-8-sig"))
    return out
