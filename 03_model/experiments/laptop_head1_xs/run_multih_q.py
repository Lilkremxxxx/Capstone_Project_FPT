"""Nhiều kỳ hạn + train lại theo quý + PatchTST (NHAT_KY_LAPTOP.md §32; --fixed: nhãn đã sửa §33, §34). So E_MHQ với E_Q.

python run_multih_q.py  ->  results/laptop/head1_xs/{multih_q.csv, multih_q_paired.csv} + preds/{MHQ,E_MHQ,E_MH}_<fold>.parquet
"""
import sys

import numpy as np
import pandas as pd

import run_mh_ext as MX
import run_multih as M
import run_rolling as RR
import run_xs as R


def main():
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    F = X.drop(columns=["ticker"])
    R.XS.assert_allowed(F.columns)
    FIXED = "--fixed" in sys.argv
    if FIXED:
        sig = pd.read_parquet(R.B.PARQUET, columns=["sigma_idio60"], filters=R.B.NO_TEST)["sigma_idio60"]
        sig.index = meta.index
        L = MX.labels(meta, MX.daily(meta, raw), sig, (1, 2, 3, 4, 5), False)
    else:
        L = M.labels_h(meta, raw)
    SFX = "c" if FIXED else ""
    y5 = meta["label_direction"].to_numpy()
    dates = meta["date"].to_numpy()
    lk = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "limit_lock_t"], filters=R.B.NO_TEST)["limit_lock_t"].to_numpy() == 1
    rows, prows = [], []
    for fold in R.B.FOLDS:
        ev = R.B.fold_split(meta, fold)[2]
        ids = meta["sample_id"].to_numpy()[ev]
        d = dates[ev]
        ranks = []
        for h in range(1, 6):
            y = np.searchsorted(R.B.CLASSES, np.where(L[h] == -9, -1, L[h]))
            P = RR.rolling(F, y, ["sector"], meta, fold, ev, valid=L[h] != -9)
            ranks.append(pd.Series(P[:, 2] - P[:, 1]).groupby(d).rank(pct=True).to_numpy())
        sc = {"MHQ": np.mean(ranks, 0)}
        pt = np.mean([pd.read_parquet(RR.H / f"preds_cls_patchtst_ob_lag1_s{s}_{fold}.parquet").set_index("sample_id")
                      .loc[ids, ["p_flat", "p_down", "p_up"]].to_numpy() for s in range(5)], axis=0)
        sc_pt = pt[:, 2] - pt[:, 1]
        mh = pd.read_parquet(R.OUT / "preds" / (f"XMH_{fold}.parquet" if FIXED else f"MH_{fold}.parquet")).set_index("sample_id").loc[ids, "score"].to_numpy()
        for k in ("E_Q", "E_S", "Q_nt", "S_nt"):
            p = pd.read_parquet(R.OUT / "preds" / f"{k}_{fold}.parquet")
            assert p["sample_id"].tolist() == ids.tolist()
            sc[k] = p["pred_excess"].to_numpy() if k.startswith("E_") else (p["p_up"] - p["p_down"]).to_numpy()
        sc["MH"] = mh
        sc["E_MHQ"] = RR.rank_mean([sc["MHQ"], sc_pt], d)
        sc["E_MH"] = RR.rank_mean([mh, sc_pt], d)
        for k in ("MHQ", "E_MHQ", "E_MH"):
            pd.DataFrame({"sample_id": ids, "score": sc[k]}).to_parquet(R.OUT / "preds" / f"{k}{SFX}_{fold}.parquet", index=False)
        nl = ~lk[ev]
        for k, v in sc.items():
            rows.append({"variant": k, "fold": fold, "AUC": round(R.auc_s(y5[ev], v), 5), "AUC_khongkhoa": round(R.auc_s(y5[ev][nl], v[nl]), 5)})
            print(rows[-1], flush=True)
        for k, base in (("E_MHQ", "E_Q"), ("E_MH", "E_S"), ("MHQ", "Q_nt"), ("MH", "S_nt")):
            lo, hi = R.paired_boot(y5[ev], d, sc[k], sc[base])
            prows.append({"variant": k, "vs": base, "fold": fold, "d_auc": round(R.auc_s(y5[ev], sc[k]) - R.auc_s(y5[ev], sc[base]), 5),
                          "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
    pd.DataFrame(rows).to_csv(R.OUT / f"multih_q{SFX}.csv", index=False)
    p = pd.DataFrame(prows)
    p.to_csv(R.OUT / f"multih_q{SFX}_paired.csv", index=False)
    t = pd.DataFrame(rows).pivot(index="variant", columns="fold", values="AUC")[["F2023", "F2024", "Fval"]]
    t["mean"] = t.mean(1)
    print(t.round(4))
    print(pd.DataFrame(rows).pivot(index="variant", columns="fold", values="AUC_khongkhoa").round(4))
    print(p.to_string(index=False))
    print(p.groupby(["variant", "vs"]).d_auc.agg(mean="mean", n_better=lambda x: int((x > 0).sum())))


if __name__ == "__main__":
    main()
