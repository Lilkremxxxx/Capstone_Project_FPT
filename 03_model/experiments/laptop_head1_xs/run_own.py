"""Cột số của tin: thay đổi sở hữu (NHAT_KY_LAPTOP.md §22). O_nt vs S_nt, O_ob vs A_ob.

python run_own.py  ->  results/laptop/head1_xs/{own.csv, own_paired.csv}
"""
import lightgbm as lgb
import numpy as np
import pandas as pd

import run_xs as R

SRC = R.TASK / "data/news_tone/ownership_fields.csv"


def own_block(meta, raw):
    o = pd.read_csv(SRC, parse_dates=["effective_trade_date"]).dropna(subset=["feat_ownership_pct_change"])
    cal = np.sort(meta["date"].unique())
    pos = {t: i for i, t in enumerate(cal)}
    o = o[o["effective_trade_date"].isin(set(cal))]
    acc = {}
    for r in o.itertuples():
        i = pos[np.datetime64(r.effective_trade_date)]
        for k in range(5):  # bài có hiệu lực ở phiên i dùng được cho t = i..i+4
            a = acc.setdefault((r.ticker, i + k), [0.0, 0.0, 0.0, 0])
            v = r.feat_ownership_pct_change
            a[0] += v
            a[1] += -v if v < 0 else 0.0
            a[2] += v if v > 0 else 0.0
            a[3] += 1
    keys = list(zip(raw["ticker"].to_numpy(), meta["date"].map(pos).to_numpy()))
    vals = np.array([acc.get(k, [np.nan, np.nan, np.nan, 0]) for k in keys], dtype=float)
    return pd.DataFrame(vals, columns=["own.net5", "own.dec5", "own.inc5", "own.n5"], index=meta.index)


def main():
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    O = own_block(meta, raw)
    y_lab = meta["label_direction"].to_numpy()
    y = np.searchsorted(R.B.CLASSES, y_lab)
    dates, exc = meta["date"].to_numpy(), meta["excess_return_5d"].to_numpy()
    has = (O["own.n5"] > 0).to_numpy()
    rows, prows = [], []
    bases = {"S_nt": X.drop(columns=["ticker"]), "A_ob": X}
    for base, Xb in bases.items():
        sc = {}
        for name, F in ((base, Xb), ("O_" + base.split("_")[1], pd.concat([Xb, O], axis=1))):
            R.XS.assert_allowed(F.columns)
            cat = [c for c in ("ticker", "sector") if c in F]
            for fold in R.B.FOLDS:
                fit, inner, ev = R.B.fold_split(meta, fold)
                w = len(fit) / (3 * np.bincount(y[fit], minlength=3))
                P = 0
                for s in R.SEEDS:
                    d_f = lgb.Dataset(F.iloc[fit], y[fit], weight=w[y[fit]], categorical_feature=cat)
                    d_i = lgb.Dataset(F.iloc[inner], y[inner], weight=w[y[inner]], reference=d_f)
                    b = lgb.train(R.PARAMS | {"seed": s}, d_f, 3000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
                    P = P + b.predict(F.iloc[ev], num_iteration=b.best_iteration) / len(R.SEEDS)
                s_ = P[:, 2] - P[:, 1]
                sc[(name, fold)] = s_
                r = R.B.score(y_lab[ev], P, s_, dates[ev], exc[ev])
                h = has[ev] & (y_lab[ev] != -1)
                rows.append({"base": base, "variant": name, "fold": fold, "AUC": round(r["AUC_UPDOWN"], 5), "IC": round(r["IC"], 5),
                             "MCC": round(r["MCC"], 5), "AUC_own_subset": round(R.auc_s(y_lab[ev][has[ev]], s_[has[ev]]), 4),
                             "n_own_subset": int(has[ev].sum())})
                print(rows[-1], flush=True)
        for fold in R.B.FOLDS:
            fit, inner, ev = R.B.fold_split(meta, fold)
            a, o = sc[(base, fold)], sc[("O_" + base.split("_")[1], fold)]
            lo, hi = R.paired_boot(y_lab[ev], dates[ev], o, a)
            prows.append({"variant": "O_" + base.split("_")[1], "vs": base, "fold": fold,
                          "d_auc": round(R.auc_s(y_lab[ev], o) - R.auc_s(y_lab[ev], a), 5), "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
    pd.DataFrame(rows).to_csv(R.OUT / "own.csv", index=False)
    p = pd.DataFrame(prows)
    p.to_csv(R.OUT / "own_paired.csv", index=False)
    print(pd.DataFrame(rows).pivot(index="variant", columns="fold", values="AUC").round(4))
    print(pd.DataFrame(rows).pivot(index="variant", columns="fold", values="AUC_own_subset").round(4))
    print(p.to_string(index=False))
    print(p.groupby("variant").d_auc.agg(mean="mean", n_better=lambda x: int((x > 0).sum())))


if __name__ == "__main__":
    main()
