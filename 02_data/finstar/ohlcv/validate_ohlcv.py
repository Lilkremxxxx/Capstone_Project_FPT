"""Kiểm tra file OHLCV đầu vào.
BẢN THAY THẾ: file validate_ohlcv.py "đính kèm" trong đặc tả không có trong thư mục nhận được.
Dùng: python validate_ohlcv.py [csv]   (mặc định: config.yaml -> paths.final_csv; exit 1 nếu có lỗi)
"""
import sys

import pandas as pd

from pipeline import io as pio
from pipeline.io import REQUIRED


def validate(path, cfg):
    v = cfg["validate"]
    errors, warns = [], []
    df = pd.read_csv(path, sep=";", encoding="utf-8-sig")
    miss = [c for c in REQUIRED if c not in df.columns]
    if miss:
        return [f"thiếu cột {miss}"], warns
    df["Ngay"] = pd.to_datetime(df["Ngay"])
    if df.duplicated(["stock_id", "Ngay"]).any():
        errors.append("trùng khóa (stock_id, Ngay)")
    cal = df["Ngay"].nunique()
    n = df.groupby("stock_id").size()
    if (n != cal).any():
        errors.append(f"lưới không đầy đủ: {n[n != cal].to_dict()} (cần {cal})")
    t = df[df["flag_no_trade"] == 0]
    nt = df[df["flag_no_trade"] == 1]
    main = ["open", "high", "low", "close", "adj_close", "volume", "ref_price", "ceiling_price", "floor_price",
            "foreign_buy_vol", "foreign_sell_vol", "matched_value"]
    na = df[main].isna().sum()
    if na.any():
        errors.append(f"ô trống ở cột chính: {na[na > 0].to_dict()}")
    first = df.groupby("stock_id").cumcount() == 0
    if df.loc[~first, "return"].isna().any():
        errors.append("return NaN ngoài phiên đầu")
    bad = (t.low > t.open) | (t.open > t.high) | (t.low > t.close) | (t.close > t.high) | (t.low <= 0)
    if bad.any():
        errors.append(f"vi phạm OHLC: {int(bad.sum())} dòng")
    out_band = (t.close > t.ceiling_price) | (t.close < t.floor_price)
    if out_band.any():
        errors.append(f"close ngoài trần/sàn: {int(out_band.sum())} dòng")
    if (t.volume <= 0).any():
        errors.append(f"phiên có giao dịch nhưng volume ≤ 0: {int((t.volume <= 0).sum())}")
    if (nt.volume != 0).any() or (nt["return"].fillna(0) != 0).any():
        errors.append("dòng no_trade có volume/return ≠ 0")
    cr = t[t.ret_method == "close/ref"]
    dev = (cr["return"] - (cr.close / cr.ref_price - 1)).abs()
    if (dev > v["return_tol"]).any():
        errors.append(f"return ≠ close/ref − 1 ở {int((dev > v['return_tol']).sum())} dòng close/ref")
    ratio = df.adj_close / df.groupby("stock_id").adj_close.shift(1)
    dev = (ratio - (1 + df["return"])).abs()[~first]
    if (dev > v["return_tol"]).any():
        errors.append(f"adj_close không khớp return ở {int((dev > v['return_tol']).sum())} dòng")
    big = (t["return"].abs() > v["warn_abs_return"]).sum()
    if big:
        warns.append(f"|return| > {v['warn_abs_return']:.0%}: {int(big)} dòng")
    bad_order = ((t.buy_order_vol <= 0) | (t.buy_order_vol < t.volume)).sum()
    if bad_order:
        warns.append(f"sổ lệnh lỗi (≤0 hoặc < volume): {int(bad_order)} dòng — pipeline đặt NaN")
    # Kiểm tra bổ sung (cảnh báo): bước giá, phòng ngoại, định nghĩa trường.
    # Ghi chú định nghĩa: volume = khớp lệnh gồm lô lẻ (Vietcap) nên không bội 100; foreign_*_vol và avg_price
    # gồm cả thỏa thuận nên có thể vượt volume / ngoài [low, high] — không phải lỗi.
    hose = t[t.band_pct == 0.07]
    step = pd.Series(10, index=hose.index).mask(hose.close >= 10000, 50).mask(hose.close >= 50000, 100)
    n_tick = int((hose.close % step > 1e-6).sum())
    if n_tick:
        warns.append(f"HOSE close sai bước giá: {n_tick} dòng")
    oth = t[t.band_pct != 0.07]
    n_tick2 = int((oth.close % 100 > 1e-6).sum())
    if n_tick2:
        warns.append(f"HNX/UPCoM close không bội 100: {n_tick2} dòng")
    if (t.foreign_current_room < 0).any():
        warns.append(f"foreign_current_room < 0: {int((t.foreign_current_room < 0).sum())} dòng")
    if (t.foreign_owned_pct > 1).any():
        errors.append(f"foreign_owned_pct > 1: {int((t.foreign_owned_pct > 1).sum())} dòng")
    return errors, warns


if __name__ == "__main__":
    pio.utf8_console()
    cfg = pio.load_config()
    errs, warns = validate(sys.argv[1] if len(sys.argv) > 1 else pio.path(cfg, "final_csv"), cfg)
    for w in warns:
        print("CẢNH BÁO:", w)
    for e in errs:
        print("LỖI:", e)
    print("SẠCH" if not errs else f"KHÔNG SẠCH ({len(errs)} lỗi)")
    sys.exit(1 if errs else 0)
