"""Đặc trưng theo mặt cắt ngang cho head 1 (HANDOFF_2026-10-23_laptop_head1_data.md bước 1, NHAT_KY_LAPTOP.md §10).

Nhãn v4 là tương đối (excess so với trung vị cùng ngày) nhưng tech/trade là số tuyệt đối của mã. Với mỗi cột c không nhị phân:
  xs_rank.<c>  hạng phần trăm trong ngày (0–1)
  xs_dm.<c>    c − trung vị cùng ngày
  sec_dm.<c>   c − trung vị cùng ngày cùng ngành; ngành < 3 mã trong ngày thì dùng xs_dm
Tính trên mọi dòng của ngày (cả head1_mask = 0): giá trị cùng ngày của mã khác đã biết lúc dự báo.
Thêm cột dựng từ raw_* (chỉ dữ liệu ≤ t; raw_* KHÔNG vào model):
  px.ret{1,5,20}_dm   tổng log lợi suất (close/ref_price, đã điều chỉnh quyền) trừ trung vị ngày, kèm px.ret*_rank
  px.val20_rank       log(giá trị khớp / TB 20 phiên của chính mã), xếp hạng trong ngày

python xs_features.py   ->  tự kiểm PIT (cắt dữ liệu sau ngày D rồi tính lại) và in số cột
"""
import numpy as np
import pandas as pd

FORBIDDEN = ("label_", "excess_", "forward_return", "sigma_idio", "explanation", "kich_ban", "nguoc_kich_ban", "gt_",
             "audit_", "head1_mask", "head2_mask", "label_end_date", "raw_", "esg.", "bctc.")
MIN_SECTOR = 3


def cross_sectional(X, date, sector, cols):
    """X: DataFrame số (NaN = thiếu), date/sector: mảng cùng độ dài. Trả DataFrame 3 × len(cols) cột."""
    key = pd.DataFrame({"d": date, "s": sector}, index=X.index)
    g_day = X[cols].groupby(key["d"])
    rank = g_day.rank(pct=True)
    dm = X[cols] - g_day.transform("median")
    g_sec = X[cols].groupby([key["d"], key["s"]])
    d_by_sector_day = key.groupby(["d", "s"])["d"]
    n_sec = d_by_sector_day.transform("size").to_numpy()
    big = np.repeat((n_sec >= MIN_SECTOR)[:, None], len(cols), axis=1)
    sec_median = g_sec.transform("median")
    sdm = (X[cols] - sec_median).where(big, dm)
    out = [rank.add_prefix("xs_rank."), dm.add_prefix("xs_dm."), sdm.add_prefix("sec_dm.")]
    return pd.concat(out, axis=1)


def price_relative(raw):
    """raw: DataFrame ticker, date, raw_close, raw_ref_price, raw_matched_value (mọi dòng không test).
    Cửa sổ lùi theo từng mã, kết thúc ở t (gồm t). Trả DataFrame cùng index với raw."""
    r = raw.sort_values(["ticker", "date"])
    lr = np.log(r["raw_close"] / r["raw_ref_price"])  # ref_price đã điều chỉnh ở ngày GDKHQ
    lr = lr.replace([np.inf, -np.inf], np.nan)
    g = lr.groupby(r["ticker"])
    out = pd.DataFrame(index=r.index)
    val = np.log(r["raw_matched_value"].where(r["raw_matched_value"] > 0))
    mean20 = np.log(r["raw_matched_value"].groupby(r["ticker"]).transform(lambda s: s.rolling(20, min_periods=20).mean()))
    for w in (1, 5, 20):
        out[f"ret{w}"] = g.transform(lambda s: s.rolling(w, min_periods=w).sum())
    out["val20"] = val - mean20
    out = out.loc[raw.index]
    d = raw["date"]
    res = {}
    for w in (1, 5, 20):
        c = out[f"ret{w}"]
        day_median = c.groupby(d).transform("median")
        res[f"px.ret{w}_dm"] = c - day_median
        res[f"px.ret{w}_rank"] = c.groupby(d).rank(pct=True)
    res["px.val20_rank"] = out["val20"].groupby(d).rank(pct=True)
    return pd.DataFrame(res, index=raw.index)


def xs_block(X, raw, sector, src_cols):
    """Mọi cột mới của biến thể B: cross_sectional(src_cols) + price_relative. X, raw cùng index/thứ tự."""
    cols = [c for c in src_cols if X[c].nunique(dropna=True) > 2]  # bỏ cột nhị phân (m_foreign, cờ)
    return pd.concat([cross_sectional(X, raw["date"].to_numpy(), sector, cols), price_relative(raw)], axis=1)


def assert_allowed(columns):
    bad = [c for c in columns if c.startswith(FORBIDDEN) or c == "y"]
    assert not bad, f"cột cấm trong đầu vào model: {bad[:10]}"


def pit_check(X, raw, sector, src_cols, n_dates=4, seed=0):
    """Cắt mọi dòng có date > D, tính lại, so dòng ngày D với bản đầy đủ. Lệch = có dùng dữ liệu tương lai."""
    full = xs_block(X, raw, sector, src_cols)
    days = np.sort(raw["date"].unique())
    rng = np.random.default_rng(seed)
    for D in rng.choice(days[60:], n_dates, replace=False):
        keep = (raw["date"] <= D).to_numpy()
        part = xs_block(X[keep], raw[keep], sector[keep], src_cols)
        at = (raw["date"][keep] == D).to_numpy()
        a, b = part[at].to_numpy(), full[keep][at].to_numpy()
        ok = np.allclose(a, b, equal_nan=True)
        assert ok, f"PIT lỗi ở ngày {pd.Timestamp(D).date()}"
        print(f"PIT ok {pd.Timestamp(D).date()} ({at.sum()} dòng, {a.shape[1]} cột)")
    return full


if __name__ == "__main__":
    import run_xs as R
    meta, X, raw, sector, src = R.load_all("ob_lag1")
    full = pit_check(X, raw, sector, src)
    assert_allowed(full.columns)
    print(full.shape, full.notna().mean().describe().round(3).to_dict())
