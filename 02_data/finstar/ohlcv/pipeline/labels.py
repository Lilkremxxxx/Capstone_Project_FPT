"""Nhãn 5 phiên và điều kiện hợp lệ của mẫu."""
import pandas as pd


def compute(c, cfg):
    """Trả về DataFrame (stock_id, date, fwd_ret_5d, y_5d, is_flat, label_end_date, label_ok)
    trên toàn lưới. label_ok: t..t+5 có giá và t+1..t+5 không có no_trade."""
    h = cfg["horizon"]
    key = c["stock_id"]
    A = c["adj_close_pit"]
    nt = c["flag_no_trade"].astype(float)
    gA = A.groupby(key, sort=False)
    fwd = gA.shift(-h) / A - 1
    # A dựng từ exp(cumsum) -> giá đi ngang cho ±1e-16 thay vì 0; quy về 0 để y_5d/is_flat đúng
    fwd = fwd.mask(fwd.abs() < cfg["labels"]["flat_tol"], 0.0)
    end_date = c["date"].groupby(key, sort=False).shift(-h)
    # số dòng no_trade trong t+1..t+h (NaN nếu vượt cuối chuỗi)
    nt_fwd = sum(nt.groupby(key, sort=False).shift(-k) for k in range(1, h + 1))
    out = pd.DataFrame({"stock_id": c["stock_id"], "date": c["date"]})
    out["fwd_ret_5d"] = fwd
    out["label_end_date"] = end_date
    out["label_ok"] = (fwd.notna() & (nt_fwd == 0)).astype(bool)
    out["y_5d"] = (fwd > 0).astype("int8")
    out["is_flat"] = (fwd == 0).astype("int8")
    return out


def add_relative(samples):
    """y_5d_rel: so với trung vị fwd_ret_5d của các mẫu hợp lệ cùng ngày t."""
    med = samples.groupby("date")["fwd_ret_5d"].transform("median")
    samples["y_5d_rel"] = (samples["fwd_ret_5d"] > med).astype("int8")
    return samples
