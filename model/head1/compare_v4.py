"""Bảng head 1: neural_v4 (trung bình xác suất các seed) so cặp với lgbm_v4 cùng biến thể, cùng fold.
ΔAUC UP/DOWN có khoảng tin cậy bootstrap khối 5 phiên (cùng khối cho cả hai model). Chỉ đọc preds đã ghi, không train.

python head1/compare_v4.py  ->  runs/head1/compare.md
"""
import glob
import os
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import neural_v4 as N  # noqa: E402

P = ["p_flat", "p_down", "p_up"]


def paired_auc(a, b, lab, n_boot=1000, seed=0):
    """(AUC a, AUC b, ΔAUC, lo, hi) trên mẫu thật UP/DOWN, bootstrap khối 5 phiên như gate_v4.auc_updown."""
    d = lab.merge(a[["sample_id"] + P], on="sample_id").merge(b[["sample_id"] + P], on="sample_id", suffixes=("_a", "_b"))
    d = d[d["label_direction"] != -1]
    y = (d["label_direction"] == 1).to_numpy()
    sa, sb = (d["p_up_a"] - d["p_down_a"]).to_numpy(), (d["p_up_b"] - d["p_down_b"]).to_numpy()
    days = np.sort(d["date"].unique())
    blk = d["date"].map({x: i // 5 for i, x in enumerate(days)}).to_numpy()
    nb = blk.max() + 1
    idx = []
    for k in range(nb):
        idx.append(np.flatnonzero(blk == k))
    rng, diff = np.random.default_rng(seed), []
    for _ in range(n_boot):
        ii = np.concatenate([idx[k] for k in rng.integers(0, len(idx), len(idx))])
        if 0 < y[ii].mean() < 1:
            auc_a = roc_auc_score(y[ii], sa[ii])
            auc_b = roc_auc_score(y[ii], sb[ii])
            diff.append(auc_a - auc_b)
    A, B = roc_auc_score(y, sa), roc_auc_score(y, sb)
    return A, B, A - B, np.quantile(diff, 0.025), np.quantile(diff, 0.975)


def main():
    S = pd.read_csv(os.path.join(N.OUT, "summary.csv"))
    g = S.groupby(["encoder", "head", "variant", "fold"]).agg(auc=("auc", "mean"), auc_sd=("auc", "std"),
                                                              inner=("inner_auc", "mean"), n=("seed", "size")).reset_index()
    wide = g.pivot_table(index=["encoder", "head", "variant"], columns="fold", values="auc")
    wide["mean3"] = wide.mean(axis=1)
    folds = N.fold_setup(list(N.G.L.FOLDS))
    rows = []
    for (enc, head, var), _ in wide.iterrows():
        for fold, (_, _, ev_lab) in folds.items():
            fs = glob.glob(os.path.join(N.OUT, f"preds_{enc}_{head}_{var}_s*_{fold}.parquet"))
            if not fs:  # lưới chưa chạy tới
                continue
            seed_preds = []
            for f in fs:
                seed_preds.append(pd.read_parquet(f))
            all_seeds = pd.concat(seed_preds)
            avg = all_seeds.groupby("sample_id", as_index=False)[P].mean()
            lg = pd.read_parquet(os.path.join(N.OUT, f"preds_lgbm_{var}_{fold}.parquet"))
            A, B, dA, lo, hi = paired_auc(avg, lg, ev_lab)
            rows.append({"encoder": enc, "head": head, "variant": var, "fold": fold, "seeds": len(fs),
                         "auc_ens": round(A, 3), "auc_lgbm": round(B, 3), "d_auc": f"{dA:+.3f} [{lo:+.3f}; {hi:+.3f}]",
                         "win": lo > 0, "lose": hi < 0})
    R = pd.DataFrame(rows)
    md = ["# Head 1 v4_1: model chuỗi thời gian so với LightGBM cùng đầu vào", "",
          "AUC UP/DOWN trên dòng chấm của từng fold (trung bình các seed). Fold = 2023 / 2024 / val, chọn epoch trên inner.", "",
          wide.round(3).sort_values("mean3", ascending=False).to_markdown(), "",
          "## So cặp (xác suất trung bình các seed) với LightGBM cùng biến thể", "",
          "`win` / `lose`: khoảng tin cậy 95% của ΔAUC nằm hẳn trên / dưới 0.", "",
          R.to_markdown(index=False), ""]
    path = os.path.join(N.OUT, "compare.md")
    open(path, "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
