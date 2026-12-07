"""Cổng kiểm nhãn v4 (B2, process_phases/14_de_xuat_nhan_v4.md). Chỉ train + val, không chạm test.

3 fold (2023, 2024, val), chia như baseline nhóm (data.select_rows), chấm bằng metrics.py của gói v4.
  bvol  luật "chỉ biến động": vol20 < ngưỡng -> FLAT, còn lại -> UP; ngưỡng chọn trên fit (MCC cao nhất)
  num   LightGBM chỉ số (106 cột + mã/ngành), 5 seed: dùng lại num_features/run_fold của exp_text_v2/lgbm_text.py
  bctc  num + 2 cột BCTC dạng sự kiện: npat_yoy chỉ bật <= 10 phiên sau bctc_available_at, kèm số phiên từ khi công bố

python data_v4/gate_v4.py  ->  data_v4/gate_result_v4.csv
So cùng điều kiện trên nhãn cũ: FINSTAR_PARQUET=FinSTAR_data_v3_2026-10-21/data/finstar_train_table_v3.parquet
  FINSTAR_MANIFEST=<.manifest.json cùng thư mục> python data_v4/gate_v4.py  ->  data_v4/gate_result_v3.csv
"""
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from sklearn.metrics import matthews_corrcoef, roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), "exp_text_v2")]
from finstar_train import data  # noqa: E402
import lgbm_text as L  # noqa: E402  (num_features, run_fold, M = metrics.py của gói)

FRESH = 10  # phiên


def bctc_event(df):
    """Số phiên giao dịch từ phiên có hiệu lực của BCTC tới t; npat_yoy chỉ giữ khi <= FRESH phiên."""
    days = np.sort(pd.to_datetime(df["date"]).unique())
    av = pd.to_datetime(df["bctc_available_at"], utc=True).dt.tz_convert("Asia/Ho_Chi_Minh").dt.tz_localize(None).dt.normalize()
    i_t = np.searchsorted(days, pd.to_datetime(df["date"]).to_numpy())
    i_av = np.searchsorted(days, av.to_numpy())  # phiên đầu tiên >= ngày có hiệu lực
    since = np.where(av.notna(), i_t - i_av, np.nan)
    assert np.nanmin(since) >= 0, "BCTC có hiệu lực sau ngày dự báo"
    fresh = since <= FRESH
    return pd.DataFrame({"ev.bctc_sessions_since": np.where(fresh, since, np.nan),
                         "ev.bctc_npat_yoy_fresh": np.where(fresh, df["bctc_npat_yoy_pct"], np.nan)},
                        index=df["sample_id"])


def bvol(vol_fit, y_fit, vol_ev):
    """Ngưỡng vol20 chọn trên fit: dưới ngưỡng -> FLAT (lớp 0), còn lại -> UP (lớp 2)."""
    ok = ~np.isnan(vol_fit)
    best = max(np.nanquantile(vol_fit, np.linspace(0.05, 0.6, 23)),
               key=lambda th: matthews_corrcoef(y_fit[ok], np.where(vol_fit[ok] < th, 0, 2)))
    cls = np.where(np.nan_to_num(vol_ev, nan=np.inf) < best, 0, 2)
    return np.eye(3)[cls]


def auc_updown(preds, labels, n_boot=500, seed=0):
    """AUC UP vs DOWN của p_up - p_down trên mẫu thật UP/DOWN, khoảng tin cậy bootstrap khối 5 phiên."""
    d = labels.merge(preds, on="sample_id")
    d = d[d["label_direction"] != -1]
    y, s = (d["label_direction"] == 1).to_numpy(), (d["p_up"] - d["p_down"]).to_numpy()
    days = np.sort(d["date"].unique())
    blk = d["date"].map({x: i // 5 for i, x in enumerate(days)}).to_numpy()
    nb = blk.max() + 1
    rng = np.random.default_rng(seed)
    vals = []
    idx = []
    for b in range(nb):
        idx.append(np.flatnonzero(blk == b))
    for _ in range(n_boot):
        ii = np.concatenate([idx[b] for b in rng.integers(0, nb, nb)])
        if np.ptp(s[ii]) > 0 and 0 < y[ii].mean() < 1:
            vals.append(roc_auc_score(y[ii], s[ii]))
    pt = roc_auc_score(y, s) if np.ptp(s) > 0 else 0.5
    return f"{pt:.3f} [{np.quantile(vals, .025):.3f}; {np.quantile(vals, .975):.3f}]" if vals else f"{pt:.3f}"


def main():
    data.verify_parquet()
    df = data.load(["tabular_safe_vector", "tabular_safe_mask", "bctc_available_at", "bctc_npat_yoy_pct"],
                   splits=("train", "val"))
    ids = df["sample_id"]
    y = pd.Series(df["y"].to_numpy(), index=ids)
    X_num = L.num_features(df)
    X_bctc = pd.concat([X_num, bctc_event(df)], axis=1)
    vol = X_num["tech.vol20"]
    # đọc nhãn trực tiếp để chạy được cả trên bảng v3 (so cùng điều kiện): FINSTAR_PARQUET=<bảng v3> + FINSTAR_MANIFEST
    have = pq.read_schema(data.PARQUET).names
    labels = pd.read_parquet(data.PARQUET, columns=[c for c in L.M.LABEL_COLS if c in have])
    labels["date"] = pd.to_datetime(labels["date"])
    if "head1_mask" in labels:
        labels = labels[labels["head1_mask"] == 1].reset_index(drop=True)
    rows = []
    for fold, year in L.FOLDS.items():
        parts = []
        for p in ("fit", "inner", "val"):
            part_rows = data.select_rows(p, fold=year)
            parts.append(part_rows["sample_id"].to_numpy())
        lab = labels.assign(split=np.where(labels["sample_id"].isin(parts[2]), "eval", "other"))
        lab.loc[lab["sample_id"].isin(parts[0]), "split"] = "train"
        ev_lab = lab[lab["split"] == "eval"]
        P = bvol(vol.loc[parts[0]].to_numpy(), y.loc[parts[0]].to_numpy(), vol.loc[parts[2]].to_numpy())
        res = {"bvol": pd.DataFrame({"sample_id": parts[2], "p_flat": P[:, 0], "p_down": P[:, 1], "p_up": P[:, 2]})}
        res["num"], it_num = L.run_fold(X_num, y, parts)
        res["bctc"], it_bctc = L.run_fold(X_bctc, y, parts)
        if fold == "Fval" and "head1_mask" in have:  # mốc cho predict_t1.py: runs/preds_{t0_lgbm_v4,bvol_v4}.parquet
            ev_df = df.set_index("sample_id").loc[parts[2]].reset_index()
            for v, name in (("num", "t0_lgbm_v4"), ("bvol", "bvol_v4")):
                p = res[v]
                data.save_preds(ev_df, p[["p_flat", "p_down", "p_up"]].to_numpy(),
                                p.get("pred_excess", p["p_up"] - p["p_down"]).to_numpy(), name)
        for v, p in res.items():
            r = L.M.evaluate(p, lab, split="eval", baseline=res["num"] if v == "bctc" else None)["all"]
            d = r.get("minus_baseline")
            rows.append({"fold": fold, "variant": v, "n": r["n"], "mcc": L.M._fmt(r["mcc"]),
                         "macro_f1": L.M._fmt(r["macro_f1"]), "ic": L.M._fmt(r["ic_mean_daily"]),
                         "auc_up_down": auc_updown(p, ev_lab) if v != "bvol" else "",
                         "acc_majority": r["accuracy_majority"],
                         "d_mcc_vs_num": L.M._fmt(d["mcc"]) if d else "", "d_ic_vs_num": L.M._fmt(d["ic_mean_daily"]) if d else "",
                         "iters": {"num": it_num, "bctc": it_bctc}.get(v, "")})
            print(rows[-1], flush=True)
    R = pd.DataFrame(rows)
    tag = os.path.basename(data.PARQUET).replace("finstar_train_table_", "").replace(".parquet", "")
    R.to_csv(os.path.join(HERE, f"gate_result_{tag}.csv"), index=False)
    print(R.drop(columns=["iters"]).to_string(index=False))


if __name__ == "__main__":
    main()
