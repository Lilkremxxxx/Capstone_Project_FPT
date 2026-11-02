"""Cửa sổ chuỗi thời gian [N, 60, 5]."""
import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view


def channels(c, cfg):
    """5 kênh theo từng dòng (NaN ở phiên thiếu)."""
    ref = c["ref_price"]
    V = c["volume"]
    w = cfg["window"]["vol_ma"]
    ma_prev = V.groupby(c["stock_id"], sort=False).transform(
        lambda x: x.rolling(w, min_periods=w).mean().shift(1))
    ch = np.column_stack([
        np.log(c["open"] / ref), np.log(c["high"] / ref), np.log(c["low"] / ref), np.log(c["close"] / ref),
        np.log(V / ma_prev),
    ])
    ch[~np.isfinite(ch)] = np.nan
    return ch


def window_ok(c, ch, cfg):
    """True tại t nếu cửa sổ 60 phiên kết thúc tại t không có no_trade và mọi giá trị hữu hạn."""
    L = cfg["window"]["length"]
    bad = (np.isnan(ch).any(axis=1) | (c["flag_no_trade"].to_numpy() == 1)).astype(float)
    nbad = pd.Series(bad).groupby(c["stock_id"].to_numpy(), sort=False).transform(
        lambda x: x.rolling(L, min_periods=L).sum())
    return (nbad == 0).to_numpy()


def build(c, ch, rows, cfg):
    """rows: chỉ số dòng (trong c) của phiên t cho từng mẫu, đã theo thứ tự mẫu. Trả về float32 [N, L, 5]."""
    L = cfg["window"]["length"]
    X = np.empty((len(rows), L, ch.shape[1]), dtype=np.float32)
    starts = c.groupby("stock_id", sort=False).cumcount().to_numpy()
    for i, t in enumerate(rows):
        assert starts[t] >= L - 1
        X[i] = ch[t - L + 1: t + 1]
    return X


def build_variant(c, rows, cfg, price="close"):
    """Bản phụ cho thí nghiệm CH1: kênh OHLC từ giá gốc (price='close') hoặc adj_close_pit
    (price='adj'), chuẩn hóa bằng giá đóng cửa ở phiên đầu cửa sổ; kênh 5 giữ nguyên.
    Với 'adj', open/high/low điều chỉnh = giá gốc × (A/close) cùng phiên."""
    L = cfg["window"]["length"]
    if price == "adj":
        k = c["adj_close_pit"] / c["close"]
    else:
        k = pd.Series(1.0, index=c.index)
    px = np.column_stack([c["open"] * k, c["high"] * k, c["low"] * k, c["close"] * k])
    vch = channels(c, cfg)[:, 4]
    X = np.empty((len(rows), L, 5), dtype=np.float32)
    for i, t in enumerate(rows):
        seg = px[t - L + 1: t + 1]
        X[i, :, :4] = np.log(seg / seg[0, 3])
        X[i, :, 4] = vch[t - L + 1: t + 1]
    return X
