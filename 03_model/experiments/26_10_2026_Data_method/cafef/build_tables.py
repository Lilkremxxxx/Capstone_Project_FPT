"""Parse raw CafeF JSON (raw/<endpoint>/*.json) into tidy parquet tables, one per source.

    python build_tables.py
"""
import json, re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
START, END = pd.Timestamp("2020-01-01"), pd.Timestamp("2026-10-26")
TZ = "Asia/Ho_Chi_Minh"

# endpoint -> (output file, date field, {raw field: (new name, multiplier)}, "activity" columns used to pick among duplicate rows)
SPECS = {
    "GDTuDoanh": ("tu_doanh.parquet", "Date", {
        "KLcpMua": ("prop_buy_volume_shares", 1), "KlcpBan": ("prop_sell_volume_shares", 1),
        "GtMua": ("prop_buy_value_vnd", 1), "GtBan": ("prop_sell_value_vnd", 1)},
        ["prop_buy_volume_shares", "prop_sell_volume_shares"]),
    "PriceHistory": ("price_putthrough.parquet", "Ngay", {
        "GiaDongCua": ("close_vnd", 1000), "GiaDieuChinh": ("adj_close_vnd", 1000),
        "GiaMoCua": ("open_vnd", 1000), "GiaCaoNhat": ("high_vnd", 1000), "GiaThapNhat": ("low_vnd", 1000),
        "KhoiLuongKhopLenh": ("matched_volume_shares", 1), "GiaTriKhopLenh": ("matched_value_vnd", 1e9),
        "KLThoaThuan": ("pt_volume_shares", 1), "GtThoaThuan": ("pt_value_vnd", 1e9)},
        ["matched_volume_shares", "pt_volume_shares"]),
    "ThongKeDL": ("order_stats.parquet", "Date", {
        "SoLenhMua": ("buy_order_count", 1), "KLDatMua": ("buy_order_volume_shares", 1),
        "KLTB1LenhMua": ("avg_buy_order_size_shares", 1),
        "SoLenhDatBan": ("sell_order_count", 1), "KLDatBan": ("sell_order_volume_shares", 1),
        "KLTB1LenhBan": ("avg_sell_order_size_shares", 1),
        "ChenhLechKL": ("order_volume_imbalance_shares", 1)},
        ["buy_order_volume_shares", "sell_order_volume_shares"]),
    "GDKhoiNgoai": ("foreign_room.parquet", "Ngay", {
        "KLMua": ("foreign_buy_volume_shares", 1), "GtMua": ("foreign_buy_value_vnd", 1),
        "KLBan": ("foreign_sell_volume_shares", 1), "GtBan": ("foreign_sell_value_vnd", 1),
        "KLGDRong": ("foreign_net_volume_shares", 1), "GTDGRong": ("foreign_net_value_vnd", 1),
        "RoomConLai": ("foreign_room_remaining_shares", 1), "DangSoHuu": ("foreign_ownership_pct", 1)},
        ["foreign_buy_volume_shares", "foreign_sell_volume_shares"]),
}

_THAYDOI = re.compile(r"^\s*([+-]?[\d.,]+)\s*\(\s*([+-]?[\d.,]+)\s*%\s*\)\s*$")


def num(x, thousands_dot=False):
    """JSON numbers pass through. Strings: '--'/'' -> NaN; '1.143.176' (dot thousands) or '-1,80' (decimal comma)."""
    if x is None or isinstance(x, (int, float)):
        return np.nan if x is None else float(x)
    s = str(x).strip().replace("−", "-")
    if s in ("", "-", "--", "N/A"):
        return np.nan
    if thousands_dot:
        s = s.replace(".", "").replace(",", "")
    else:
        s = s.replace(".", "").replace(",", ".")  # vi-VN: dot = thousands, comma = decimal
    return float(s)


def thaydoi(x):
    """'-1,80 (-3,02%)' -> (-1.80, -3.02). NaN pair if unparseable."""
    m = _THAYDOI.match(str(x or ""))
    return (num(m.group(1)), num(m.group(2))) if m else (np.nan, np.nan)


def load_rows(endpoint):
    rows = []
    for f in sorted((HERE / "raw" / endpoint).glob("*.json")):
        j = json.loads(f.read_text(encoding="utf-8"))
        ticker = j["request"]["ticker"]
        for p in j["pages"]:
            d = p["Data"]["Data"] or {}
            for i, r in enumerate(d.get("ListDataTudoanh") or [] if endpoint == "GDTuDoanh" else d):
                rows.append({**r, "_ticker": ticker, "_order": len(rows)})
    return rows


def build(endpoint):
    out, date_field, fields, activity = SPECS[endpoint]
    raw = load_rows(endpoint)
    df = pd.DataFrame({"ticker": [r["_ticker"] for r in raw],
                       "date": pd.to_datetime([r[date_field] for r in raw], format="%d/%m/%Y"),
                       "_order": [r["_order"] for r in raw]})
    assert all(r["Symbol"] == r["_ticker"] for r in raw), "Symbol in payload differs from requested ticker"
    for k, (name, mult) in fields.items():
        df[name] = [num(r.get(k), thousands_dot=(k == "ChenhLechKL")) * mult for r in raw]
    if endpoint == "PriceHistory":
        ch = [thaydoi(r.get("ThayDoi")) for r in raw]
        df["change_vnd"] = [c[0] * 1000 for c in ch]
        df["change_pct"] = [c[1] for c in ch]
        for c in ["close_vnd", "adj_close_vnd", "open_vnd", "high_vnd", "low_vnd", "change_vnd"]:
            df[c] = df[c].round(2)  # kill float noise from x1000
        for c in ["matched_value_vnd", "pt_value_vnd"]:
            df[c] = df[c].round(0)  # source only has 2 decimals of billion VND -> precision 10 million VND
    elif endpoint in ("ThongKeDL", "GDKhoiNgoai"):
        ch = [thaydoi(r.get("ThayDoi")) for r in raw]  # here the first number is the close price (thousand VND)
        df["close_vnd"] = [round(c[0] * 1000, 2) for c in ch]
        df["change_pct"] = [c[1] for c in ch]
    if endpoint == "ThongKeDL":
        # CafeF returns all-zero order stats on some days the stock clearly traded -> treat as missing, not as zero
        empty = (df.buy_order_count.fillna(0) + df.sell_order_count.fillna(0)) == 0
        df.loc[empty, [v[0] for v in fields.values()]] = np.nan
    if endpoint == "GDTuDoanh":
        df["prop_net_volume_shares"] = df.prop_buy_volume_shares - df.prop_sell_volume_shares
        df["prop_net_value_vnd"] = df.prop_buy_value_vnd - df.prop_sell_value_vnd

    df = df[(df.date >= START) & (df.date <= END)]
    # duplicates (seen in GDKhoiNgoai 2020-2021: same day repeated, one copy with volume /10) -> keep the row with
    # the largest activity, ties -> last row returned; n_raw_rows shows how many rows were collapsed
    df["n_raw_rows"] = df.groupby(["ticker", "date"]).date.transform("size").astype("int16")
    df["_act"] = df[activity].fillna(0).sum(axis=1)
    df = (df.sort_values(["ticker", "date", "_act", "_order"])
            .drop_duplicates(["ticker", "date"], keep="last")
            .drop(columns=["_act", "_order"]).reset_index(drop=True))
    assert not df.duplicated(["ticker", "date"]).any()

    # available_at: end-of-day stats at 15:30 local on the trading day; tu doanh is published after close -> next day 08:00
    if endpoint == "GDTuDoanh":
        df["available_at"] = (df.date + pd.Timedelta(days=1, hours=8)).dt.tz_localize(TZ)
    else:
        df["available_at"] = (df.date + pd.Timedelta(hours=15, minutes=30)).dt.tz_localize(TZ)
    df.to_parquet(HERE / out, index=False)
    print(f"{out}: {len(df)} rows, {df.ticker.nunique()} tickers, {df.date.min().date()}..{df.date.max().date()}, "
          f"{int((df.n_raw_rows > 1).sum())} (ticker,date) collapsed from duplicates")
    return df


def _selftest():
    assert num("1.143.176", thousands_dot=True) == 1143176
    assert num("-2.589.370", thousands_dot=True) == -2589370
    assert num("--") != num("--")  # NaN
    assert thaydoi("-1,80 (-3,02%)") == (-1.80, -3.02)
    assert thaydoi("57,90 (+0,95%)") == (57.90, 0.95)
    assert thaydoi("0 (0,00%)") == (0.0, 0.0)


if __name__ == "__main__":
    _selftest()
    for ep in SPECS:
        build(ep)
