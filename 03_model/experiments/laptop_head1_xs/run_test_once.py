"""Chấm test MỘT LẦN cho MHQc (NHAT_KY_LAPTOP.md §38). Script duy nhất được đọc dòng test.

python run_test_once.py --check   ->  chỉ in fit / inner / eval và mốc quý, không train, không chấm
python run_test_once.py           ->  results/laptop/head1_xs/{test_once.csv, test_once_paired.csv, test_once_quarter.csv}
                                      + preds/{MHQc,XMH,Q_nt,S_nt,A_ob}_Ftest.parquet
"""
import os
import sys

os.environ["FINSTAR_ALLOW_TEST"] = "1"

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import run_mh_ext as MX  # noqa: E402
import run_rolling as RR  # noqa: E402
import run_xs as R  # noqa: E402

FOLD = "Ftest"


def main():
    meta, X = R.build("A_ob")
    assert (meta["split"] == "test").any()
    fit0, inner0, ev = R.B.fold_split(meta, FOLD)
    print(R.B.describe(meta, (fit0, inner0, ev), FOLD), flush=True)
    dates = meta["date"].to_numpy()
    assert dates[inner0].max() < dates[ev].min() and (meta["split"].to_numpy()[ev] == "test").all()
    if "--check" in sys.argv:
        for q in RR.quarter_starts(dates[ev]):
            print(q, int((pd.PeriodIndex(pd.to_datetime(dates[ev]), freq="Q") == q).sum()), "dòng eval")
        return
    raw = R.load_all("ob_lag1")[2]
    F = X.drop(columns=["ticker"])
    R.XS.assert_allowed(F.columns)
    R.XS.assert_allowed(X.columns)
    tab = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "sigma_idio60", "limit_lock_t"])
    tab = tab.set_index("sample_id").loc[meta["sample_id"].to_numpy()]
    sigma = pd.Series(tab["sigma_idio60"].to_numpy(), index=meta.index)
    lk = tab["limit_lock_t"].to_numpy() == 1
    L = MX.labels(meta, MX.daily(meta, raw), sigma, (1, 2, 3, 4, 5), False)
    y5 = meta["label_direction"].to_numpy()
    y = np.searchsorted(R.B.CLASSES, y5)
    exc = meta["excess_return_5d"].to_numpy()
    pos = meta["date"].map({t: i for i, t in enumerate(np.sort(meta["date"].unique()))}).to_numpy()
    ids, de = meta["sample_id"].to_numpy()[ev], dates[ev]
    rk_q, rk_s = [], []
    for h in range(1, 6):
        ok = L[h] != -9
        yh = np.searchsorted(R.B.CLASSES, np.where(ok, L[h], -1))
        P = RR.rolling(F, yh, ["sector"], meta, FOLD, ev, valid=ok)
        rk_q.append(pd.Series(P[:, 2] - P[:, 1]).groupby(de).rank(pct=True).to_numpy())
        fit = fit0[ok[fit0] & (pos[fit0] + h < pos[inner0].min())]
        inner = inner0[ok[inner0] & (pos[inner0] + h < pos[ev].min())]
        rk_s.append(pd.Series(MX.fit_score(F, yh, fit, inner, ev)).groupby(de).rank(pct=True).to_numpy())
        print(f"h={h} xong", flush=True)
    sc = {"MHQc": np.mean(rk_q, 0), "XMH": np.mean(rk_s, 0)}
    P = RR.rolling(F, y, ["sector"], meta, FOLD, ev)
    sc["Q_nt"] = P[:, 2] - P[:, 1]
    P = RR.train_predict(F, y, ["sector"], fit0, inner0, ev)
    sc["S_nt"] = P[:, 2] - P[:, 1]
    P = R.fit_cls(X, y, fit0, inner0, ev)[0]
    sc["A_ob"] = P[:, 2] - P[:, 1]
    for k, v in sc.items():
        pd.DataFrame({"sample_id": ids, "score": v}).to_parquet(R.OUT / "preds" / f"{k}_{FOLD}.parquet", index=False)
    yv, nl, zero = y5[ev], ~lk[ev], np.zeros(len(ev))
    qv = pd.PeriodIndex(pd.to_datetime(de), freq="Q").astype(str).to_numpy()
    rows, prows, qrows = [], [], []
    for k, v in sc.items():
        lo, hi = R.paired_boot(yv, de, v, zero)
        rows.append({"model": k, "AUC": round(R.auc_s(yv, v), 5), "ci_lo": round(0.5 + lo, 5), "ci_hi": round(0.5 + hi, 5),
                     "AUC_khongkhoa": round(R.auc_s(yv[nl], v[nl]), 5), "IC": round(R.B.daily_ic(de, v, exc[ev]), 5),
                     "n_eval": len(ev), "n_days": len(np.unique(de))})
        for q in np.unique(qv):
            m = qv == q
            qrows.append({"model": k, "quarter": q, "AUC": round(R.auc_s(yv[m], v[m]), 5), "n": int(m.sum())})
    for k, base in (("MHQc", "Q_nt"), ("MHQc", "A_ob"), ("MHQc", "XMH")):
        lo, hi = R.paired_boot(yv, de, sc[k], sc[base])
        prows.append({"model": k, "vs": base, "d_auc": round(R.auc_s(yv, sc[k]) - R.auc_s(yv, sc[base]), 5),
                      "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
    t, p, qt = pd.DataFrame(rows), pd.DataFrame(prows), pd.DataFrame(qrows)
    t.to_csv(R.OUT / "test_once.csv", index=False)
    p.to_csv(R.OUT / "test_once_paired.csv", index=False)
    qt.to_csv(R.OUT / "test_once_quarter.csv", index=False)
    print(t.to_string(index=False))
    print(p.to_string(index=False))
    print(qt.pivot(index="model", columns="quarter", values="AUC").round(4).to_string())


if __name__ == "__main__":
    main()
