"""Ghép dữ liệu mới (CafeF + lịch chỉ số) vào ready_to_train_v4_4 thành cột ext_* theo sample_id.

Chạy: python merge_ext.py   (từ thư mục 26_10_2026_Data_method)
Ra:   merged/ext_features.parquet (sample_id + ext_*), merged/ready_to_train_v4_4_ext.parquet (bảng gốc + ext_*),
      merged/ext_manifest.json (sha256, định nghĩa, độ phủ).
Luật thời điểm: dự báo lúc 14:45 ngày t, nên số cuối ngày chỉ lấy của phiên < t (as-of nghiêm ngặt);
sự kiện chỉ số chỉ dùng khi first_usable_date <= t. Dữ liệu trong phiên (intraday/) không ghép: chỉ có từ 27/07/2026.
"""
import hashlib
import json
import os

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "base", "ready_to_train_v4_4.parquet")
BASE_SHA = "d1d3f1b74ca66dd8dea50e0b939a5b2372b6b3928a8a163b409aafa727341167"
OUT = os.path.join(HERE, "merged")
STALE_DAYS = 15  # bỏ giá trị cũ hơn 15 ngày lịch (mã ngừng giao dịch lâu)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def ratio(a, b):
    return (a / b.where(b != 0)).astype(float)


def daily_features():
    """Một dòng mỗi (ticker, ngày giao dịch) của CafeF, cột ext_* là số của chính ngày đó."""
    rd = lambda f: pd.read_parquet(os.path.join(HERE, "cafef", f)).drop(columns=["available_at", "n_raw_rows"], errors="ignore")
    P, T, O, F = rd("price_putthrough.parquet"), rd("tu_doanh.parquet"), rd("order_stats.parquet"), rd("foreign_room.parquet")
    D = (P[["ticker", "date", "close_vnd", "matched_volume_shares", "matched_value_vnd", "pt_volume_shares", "pt_value_vnd"]]
         .merge(T, on=["ticker", "date"], how="left")
         .merge(O.drop(columns=["close_vnd", "change_pct"]), on=["ticker", "date"], how="left")
         .merge(F[["ticker", "date", "foreign_room_remaining_shares"]], on=["ticker", "date"], how="left")
         .sort_values(["ticker", "date"]).reset_index(drop=True))
    # Tự doanh: trước ngày đầu tiên CafeF có số của mã = NaN; sau đó ngày vắng = không giao dịch = 0.
    first_t = T.groupby("ticker")["date"].min()
    after = D["date"] >= D["ticker"].map(first_t)
    for c in ["prop_buy_value_vnd", "prop_sell_value_vnd", "prop_net_value_vnd"]:
        D.loc[after, c] = D.loc[after, c].fillna(0.0)
    g = D.groupby("ticker", sort=False)
    sum5 = lambda c: g[c].transform(lambda s: s.rolling(5, min_periods=3).sum())
    X = D[["ticker", "date"]].copy()
    # Tự doanh gồm cả thoả thuận, nên chia cho tổng giá trị khớp + thoả thuận.
    D["total_value_vnd"] = D["matched_value_vnd"] + D["pt_value_vnd"].fillna(0)
    X["ext_prop_net_1d"] = ratio(D["prop_net_value_vnd"], D["total_value_vnd"])
    X["ext_prop_net_5d"] = ratio(sum5("prop_net_value_vnd"), sum5("total_value_vnd"))
    X["ext_prop_gross_1d"] = ratio(D["prop_buy_value_vnd"] + D["prop_sell_value_vnd"], D["total_value_vnd"])
    X["ext_pt_share_1d"] = ratio(D["pt_value_vnd"], D["total_value_vnd"])
    X["ext_pt_share_5d"] = ratio(sum5("pt_value_vnd"), sum5("total_value_vnd"))
    # CafeF làm tròn giá trị thoả thuận tới 10 triệu đồng: chỉ tính chênh giá khi >= 1 tỷ (sai số <= 0,5%).
    pt_big = D["pt_value_vnd"].where(D["pt_value_vnd"] >= 1e9)
    X["ext_pt_premium_1d"] = ratio(ratio(pt_big, D["pt_volume_shares"]), D["close_vnd"]) - 1
    # Không thể xảy ra → lỗi số của CafeF: ròng > tổng GT, mua+bán > 2×tổng GT, giá thoả thuận ngoài biên độ (±7% quanh tham chiếu).
    bad = (X["ext_prop_net_1d"].abs() > 1) | (X["ext_prop_gross_1d"] > 2)
    X.loc[bad, ["ext_prop_net_1d", "ext_prop_gross_1d"]] = np.nan
    X.loc[X["ext_pt_premium_1d"].abs() > 0.15, "ext_pt_premium_1d"] = np.nan
    bv, sv, bc, sc = (D[c] for c in ["buy_order_volume_shares", "sell_order_volume_shares", "buy_order_count", "sell_order_count"])
    X["ext_obi_1d"] = ratio(bv - sv, bv + sv)
    X["ext_obc_1d"] = ratio(bc - sc, bc + sc)
    X["ext_obc5"] = X.groupby("ticker", sort=False)["ext_obc_1d"].transform(lambda s: s.rolling(5, min_periods=3).mean())
    X["ext_size_ratio_1d"] = np.log(ratio(D["avg_buy_order_size_shares"], D["avg_sell_order_size_shares"]).where(lambda s: s > 0))
    adv20 = g["matched_volume_shares"].transform(lambda s: s.rolling(20, min_periods=10).mean())
    X["ext_room_days"] = np.log1p(ratio(D["foreign_room_remaining_shares"], adv20).clip(lower=0))
    return X.replace([np.inf, -np.inf], np.nan)


def asof_prev(keys, X):
    """Gắn cho mỗi (ticker, t) số của phiên CafeF gần nhất < t, không cũ hơn STALE_DAYS."""
    L = keys[["sample_id", "ticker", "t"]].sort_values("t")
    R = X.rename(columns={"date": "src_date"}).sort_values("src_date")
    M = pd.merge_asof(L, R, left_on="t", right_on="src_date", by="ticker", direction="backward",
                      allow_exact_matches=False, tolerance=pd.Timedelta(days=STALE_DAYS))
    ok = M["src_date"].notna()
    assert (M.loc[ok, "src_date"] < M.loc[ok, "t"]).all(), "rò rỉ: số cùng ngày hoặc tương lai"
    return M.drop(columns=["ticker", "t", "src_date"])


def event_features(keys):
    E = pd.read_csv(os.path.join(HERE, "index_events", "index_events.csv"),
                    parse_dates=["announce_date", "first_usable_date", "effective_date"])
    E = E[E["action"].isin(["add", "delete"]) & E["ticker"].isin(keys["ticker"].unique())]
    # Dòng lấy từ dự báo (broker, hoặc ngày công bố = ngày bài dự báo) chỉ thành add/delete khi dự báo đúng:
    # dùng ngày dự báo là biết trước kết quả → bỏ. Trùng thì giữ dòng đã xác minh (HOSE).
    guess = (E["source_type"] == "broker") | E["note"].fillna("").str.contains(
        "announce_date = estimate publication date", regex=False)
    n_drop = int(guess.sum())
    E = (E[~guess].sort_values(["verified", "announce_date"], ascending=[False, True])
         .drop_duplicates(["index", "review_period", "ticker", "action"]))
    out = pd.DataFrame(index=keys.index)
    out["ext_idx_add_pending"] = 0
    out["ext_idx_del_pending"] = 0
    out["ext_idx_days_to_eff"] = np.nan
    out["ext_idx_recent_eff"] = 0  # +1 vào / −1 ra trong 14 ngày lịch sau ngày hiệu lực
    tk, t = keys["ticker"].to_numpy(), keys["t"]
    for e in E.itertuples():
        m = tk == e.ticker
        pend = m & (e.first_usable_date <= t).to_numpy() & (t < e.effective_date).to_numpy()
        sign = 1 if e.action == "add" else -1
        out.loc[pend, "ext_idx_add_pending" if sign > 0 else "ext_idx_del_pending"] += 1
        d = (e.effective_date - t[pend]).dt.days
        out.loc[pend, "ext_idx_days_to_eff"] = np.fmin(out.loc[pend, "ext_idx_days_to_eff"], d)
        rec = m & (e.effective_date <= t).to_numpy() & (t < e.effective_date + pd.Timedelta(days=14)).to_numpy() \
            & (e.first_usable_date <= t).to_numpy()
        out.loc[rec, "ext_idx_recent_eff"] += sign
    return out, len(E), n_drop


def main():
    os.sys.stdout.reconfigure(encoding="utf-8")  # console Windows mặc định cp1252
    assert sha256(BASE) == BASE_SHA, "bảng gốc không đúng v4_4"
    keys = pq.read_table(BASE, columns=["sample_id", "ticker", "date", "split"]).to_pandas()
    keys["t"] = pd.to_datetime(keys["date"]).astype("datetime64[us]")  # cùng đơn vị với cột date của CafeF
    assert keys["sample_id"].is_unique
    X = daily_features()
    feats = keys[["sample_id"]].merge(asof_prev(keys, X), on="sample_id", how="left")
    ev, n_ev, n_drop = event_features(keys)
    feats = pd.concat([feats, ev], axis=1)
    assert len(feats) == len(keys) and (feats["sample_id"].to_numpy() == keys["sample_id"].to_numpy()).all()
    cols = [c for c in feats.columns if c.startswith("ext_")]
    os.makedirs(OUT, exist_ok=True)
    p_feat = os.path.join(OUT, "ext_features.parquet")
    feats.to_parquet(p_feat, index=False)
    base = pq.read_table(BASE)
    for c in cols:
        base = base.append_column(c, pa.array(feats[c].to_numpy(dtype=float)))
    p_all = os.path.join(OUT, "ready_to_train_v4_4_ext.parquet")
    pq.write_table(base, p_all)
    cov = feats[cols].notna().groupby(keys["split"]).mean().round(3)
    cov.loc["train_2023+"] = feats.loc[(keys["split"] == "train") & (keys["t"] >= "2023-01-01"), cols].notna().mean().round(3)
    print(cov.T.to_string())
    man = {
        "base": {"file": BASE, "sha256": BASE_SHA},
        "inputs": {f: sha256(os.path.join(HERE, f)) for f in [
            "cafef/price_putthrough.parquet", "cafef/tu_doanh.parquet", "cafef/order_stats.parquet",
            "cafef/foreign_room.parquet", "index_events/index_events.csv"]},
        "outputs": {"ext_features.parquet": sha256(p_feat), "ready_to_train_v4_4_ext.parquet": sha256(p_all)},
        "rule": "số cuối ngày: phiên CafeF gần nhất < ngày t, cũ tối đa 15 ngày lịch; sự kiện: first_usable_date <= t",
        "index_events_used": n_ev, "index_events_dropped_forecast_dates": n_drop,
        "columns": cols, "coverage_by_split": cov.to_dict(),
    }
    json.dump(man, open(os.path.join(OUT, "ext_manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"OK {len(feats)} dòng, {len(cols)} cột ext_*, sự kiện dùng {n_ev}, bỏ {n_drop} -> {p_all}")


if __name__ == "__main__":
    main()
