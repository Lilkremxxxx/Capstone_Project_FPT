"""Đường học theo số mã train (NHAT_KY_LAPTOP.md §14): có nên thêm mã ngoài 48 mã cho head 1 không?
Chấm trên 16 mã cố định; train trên 16 mã đó + k mã khác (k = 0, 16, 32); 3 cách chia ngẫu nhiên × 3 fold × 3 seed.
Đặc trưng A_ob, tham số LightGBM như run_xs (num_threads 8).

python ticker_curve.py  ->  results/laptop/head1_xs/ticker_curve.csv
"""
import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

import run_xs as R


def main():
    meta, F = R.build("A_ob")
    y_lab = meta["label_direction"].to_numpy()
    y = np.searchsorted(R.B.CLASSES, y_lab)
    tick = R.load_all("ob_lag1")[2]["ticker"].to_numpy()
    names = np.array(sorted(set(tick) - {"ITA"}))
    rows = []
    for split in range(3):
        rng = np.random.default_rng(100 + split)
        perm = rng.permutation(names)
        ev_t, others = perm[:16], perm[16:]
        for fold in R.B.FOLDS:
            fit, inner, ev = R.B.fold_split(meta, fold)
            ev = ev[np.isin(tick[ev], ev_t)]
            for k in (0, 16, 32):
                tr_t = np.r_[ev_t, others[:k]]
                f, i = fit[np.isin(tick[fit], tr_t)], inner[np.isin(tick[inner], tr_t)]
                w = len(f) / (3 * np.bincount(y[f], minlength=3))
                s = 0
                for seed in range(3):
                    d_f = lgb.Dataset(F.iloc[f], y[f], weight=w[y[f]], categorical_feature=["ticker", "sector"])
                    d_i = lgb.Dataset(F.iloc[i], y[i], weight=w[y[i]], reference=d_f)
                    b = lgb.train(R.PARAMS | {"seed": seed}, d_f, 3000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
                    P = b.predict(F.iloc[ev], num_iteration=b.best_iteration)
                    s = s + (P[:, 2] - P[:, 1]) / 3
                m = y_lab[ev] != -1
                rows.append({"split": split, "fold": fold, "n_train_tickers": 16 + k, "n_fit": len(f),
                             "auc": roc_auc_score(y_lab[ev][m] == 1, s[m])})
                print(rows[-1], flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(R.OUT / "ticker_curve.csv", index=False)
    t = out.pivot_table(index="n_train_tickers", columns="fold", values="auc", aggfunc="mean")
    t["mean"] = t.mean(1)
    print(t.round(4))


if __name__ == "__main__":
    main()
