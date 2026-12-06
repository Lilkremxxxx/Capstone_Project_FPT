"""Nhiều kỳ hạn làm mục tiêu: 5 LightGBM (h = 1..5) cùng đầu vào, gộp trung bình hạng (NHAT_KY_LAPTOP.md §31).

python run_multih.py  ->  results/laptop/head1_xs/{multih.csv, multih_paired.csv}
"""
import lightgbm as lgb
import numpy as np
import pandas as pd

import run_xs as R

K = 0.270749  # hệ số FLAT của nhãn v4


def labels_h(meta, raw):
    d = pd.DataFrame({"ticker": raw["ticker"].to_numpy(), "date": meta["date"].to_numpy(),
                      "r": raw["raw_close"].to_numpy() / raw["raw_ref_price"].to_numpy() - 1}, index=meta.index)
    d["rx"] = 100 * (d["r"].clip(-0.2, 0.2) - d.groupby("date")["r"].transform("median"))  # điểm %
    d = d.sort_values(["ticker", "date"])
    g = d.groupby("ticker")["rx"]
    cum = 0
    sig = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "sigma_idio60"], filters=R.B.NO_TEST)
    assert sig["sample_id"].tolist() == meta["sample_id"].tolist()
    sigma = pd.Series(sig["sigma_idio60"].to_numpy(), index=meta.index)
    out = {}
    for h in range(1, 5):
        cum = cum + g.shift(-h)
        ex = cum.loc[meta.index]
        lab = np.select([ex.abs() < K * sigma * np.sqrt(h), ex > 0], [-1, 1], 0)
        out[h] = np.where(ex.notna() & sigma.notna(), lab, -9)
    out[5] = meta["label_direction"].to_numpy()
    return out


def main():
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    F = X.drop(columns=["ticker"])
    R.XS.assert_allowed(F.columns)
    L = labels_h(meta, raw)
    y5 = meta["label_direction"].to_numpy()
    lk = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "limit_lock_t"], filters=R.B.NO_TEST)["limit_lock_t"].to_numpy() == 1
    dates, exc = meta["date"].to_numpy(), meta["excess_return_5d"].to_numpy()
    rows, prows = [], []
    for fold in R.B.FOLDS:
        fit0, inner0, ev = R.B.fold_split(meta, fold)
        ranks, sc = [], {}
        for h in range(1, 6):
            yl = L[h]
            fit, inner = fit0[yl[fit0] != -9], inner0[yl[inner0] != -9]
            y = np.searchsorted(R.B.CLASSES, np.where(yl == -9, -1, yl))
            w = len(fit) / (3 * np.bincount(y[fit], minlength=3))
            P = 0
            for s in R.SEEDS:
                d_f = lgb.Dataset(F.iloc[fit], y[fit], weight=w[y[fit]], categorical_feature=["sector"])
                d_i = lgb.Dataset(F.iloc[inner], y[inner], weight=w[y[inner]], reference=d_f)
                b = lgb.train(R.PARAMS | {"seed": s}, d_f, 3000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
                P = P + b.predict(F.iloc[ev], num_iteration=b.best_iteration) / len(R.SEEDS)
            s_ = P[:, 2] - P[:, 1]
            sc[h] = s_
            R.B.write_preds(meta, ev, P, s_, R.OUT / "preds" / f"MH_H{h}_{fold}.parquet")
            ranks.append(pd.Series(s_).groupby(dates[ev]).rank(pct=True).to_numpy())
            r = R.B.score(y5[ev], P, s_, dates[ev], exc[ev])
            rows.append({"variant": f"H{h}", "fold": fold, "AUC": round(r["AUC_UPDOWN"], 5), "IC": round(r["IC"], 5), "n_fit": len(fit)})
            print(rows[-1], flush=True)
        mh = np.mean(ranks, 0)
        nl = ~lk[ev]
        pd.DataFrame({"sample_id": meta["sample_id"].iloc[ev].to_numpy(), "score": mh}).to_parquet(R.OUT / "preds" / f"MH_{fold}.parquet", index=False)
        rows.append({"variant": "MH", "fold": fold, "AUC": round(R.auc_s(y5[ev], mh), 5)})
        mh25 = np.mean(ranks[1:], 0)  # mô tả: bỏ H1
        rows.append({"variant": "MH_H2-5", "fold": fold, "AUC": round(R.auc_s(y5[ev], mh25), 5)})
        for v, s_ in [("MH", mh), ("MH_H2-5", mh25)] + [(f"H{h}", sc[h]) for h in range(1, 6)]:
            rows.append({"variant": v + "_khongkhoa", "fold": fold, "AUC": round(R.auc_s(y5[ev][nl], s_[nl]), 5)})
        print(rows[-1], flush=True)
        lo, hi = R.paired_boot(y5[ev], dates[ev], mh, sc[5])
        prows.append({"variant": "MH", "vs": "S_nt(H5)", "fold": fold, "d_auc": round(R.auc_s(y5[ev], mh) - R.auc_s(y5[ev], sc[5]), 5),
                      "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
    pd.DataFrame(rows).to_csv(R.OUT / "multih.csv", index=False)
    p = pd.DataFrame(prows)
    p.to_csv(R.OUT / "multih_paired.csv", index=False)
    print(pd.DataFrame(rows).pivot(index="variant", columns="fold", values="AUC").round(4))
    print(p.to_string(index=False))
    print(p.d_auc.agg(["mean", lambda x: int((x > 0).sum())]))


if __name__ == "__main__":
    main()
