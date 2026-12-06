"""Mốc LightGBM so cặp với head1/neural_v4.py: cùng fold, cùng nhãn, cùng biến thể sổ lệnh/khối ngoại, bỏ esg/bctc.
Mô hình và tham số y như gate_v4 (exp_text_v2/lgbm_text.run_fold: 5 seed, dừng sớm trên inner); khác gate_v4 ở chỗ ghi
preds cả 3 fold. Biến thể all = đúng mốc trên board (mọi nhóm token gốc), để kiểm tái lập 0,578 / 0,522 / 0,518.

python head1/lgbm_v4.py  ->  runs/head1/preds_lgbm_<variant>_<fold>.parquet + runs/head1/summary_lgbm.csv
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import neural_v4 as N  # noqa: E402  (data, G = gate_v4, LAG, fold_setup, TOKENS_*)

data, G = N.data, N.G


def features(df, variant):
    data.TOKENS = N.TOKENS_LAG1 if variant == "ob_lag1" else N.TOKENS_ORIG
    X = G.L.num_features(df)
    if variant != "all":
        X = X.drop(columns=[c for c in X if c.startswith(("esg.", "bctc."))])
    if variant == "no_ob":
        X[[f"{g}.{c}" for g, cols in N.LAG.items() for c in cols]] = np.nan  # LightGBM: NaN = thiếu
    return X


def main():
    data.verify_parquet()
    df = data.load(["tabular_safe_vector", "tabular_safe_mask"], splits=("train", "val"))
    y = pd.Series(df["y"].to_numpy(), index=df["sample_id"])
    split = pd.Series(df["split"].to_numpy(), index=df["sample_id"])
    folds = N.fold_setup(list(G.L.FOLDS))
    path = os.path.join(N.OUT, "summary_lgbm.csv")
    for variant in ("no_ob", "ob_lag1", "orig", "all"):
        X = features(df, variant)
        print(variant, X.shape, flush=True)
        for fold, (ids, lab, ev_lab) in folds.items():
            p, iters = G.L.run_fold(X, y, ids)
            p.insert(1, "split", split.loc[p["sample_id"]].to_numpy())
            G.L.M.check_preds(p, lab)
            p.to_parquet(os.path.join(N.OUT, f"preds_lgbm_{variant}_{fold}.parquet"), index=False)
            res = G.L.M.evaluate(p, lab, split="eval")["all"]
            yv = y.loc[p["sample_id"]].to_numpy()
            o = p[["p_flat", "p_down", "p_up"]].to_numpy()
            row = {"encoder": "lgbm", "variant": variant, "fold": fold, "auc": round(N.auc_ud(yv, o), 4),
                   "auc_ci": G.auc_updown(p, ev_lab), "mcc": G.L.M._fmt(res["mcc"]), "ic": G.L.M._fmt(res["ic_mean_daily"]),
                   "macro_f1": G.L.M._fmt(res["macro_f1"]), "logloss": round(N.log_loss(yv, o, labels=[0, 1, 2]), 4),
                   "pred_flat": round(float((o.argmax(1) == 0).mean()), 3), "n": len(p), "iters": iters}
            pd.DataFrame([row]).to_csv(path, mode="a", header=not os.path.exists(path), index=False)
            print(row, flush=True)


if __name__ == "__main__":
    main()
