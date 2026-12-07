"""Phần B (NHAT_KY_LAPTOP.md §17): LightGBM train lại theo quý (walk-forward) và ensemble với PatchTST.
Chấm trên đúng dòng chấm của fold tĩnh (run_xs) để so ghép cặp.

python run_rolling.py  ->  results/laptop/head1_xs/{rolling.csv, rolling_paired.csv} + preds/{Q_nt,Q_ob,S_nt,E_S,E_Q}_<fold>.parquet
"""
import lightgbm as lgb
import numpy as np
import pandas as pd

import run_xs as R

PURGE, FRAC = 5, 0.1
H = R.TASK / "results/laptop/head1"


def quarter_starts(dates_ev):
    q = pd.PeriodIndex(pd.to_datetime(dates_ev), freq="Q")
    return sorted(set(q))


def train_predict(F, y, cat, fit, inner, pred_idx):
    class_counts = np.bincount(y[fit], minlength=3)
    w = len(fit) / (3 * class_counts)
    P = 0
    for s in R.SEEDS:
        d_f = lgb.Dataset(F.iloc[fit], y[fit], weight=w[y[fit]], categorical_feature=cat)
        d_i = lgb.Dataset(F.iloc[inner], y[inner], weight=w[y[inner]], reference=d_f)
        b = lgb.train(R.PARAMS | {"seed": s}, d_f, 3000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
        seed_pred = b.predict(F.iloc[pred_idx], num_iteration=b.best_iteration)
        P = P + seed_pred / len(R.SEEDS)
    return P


def rolling(F, y, cat, meta, fold, ev, valid=None):
    """Dự báo cho các dòng ev bằng model train lại đầu mỗi quý (valid: chỉ fit/inner trên dòng có nhãn, §32)."""
    dates, split = meta["date"].to_numpy(), meta["split"].to_numpy()
    ok = meta["head1_mask"].to_numpy() == 1
    splits_by_fold = {"Fval": ["train", "val"], "Ftest": ["train", "val", "test"]}
    allowed_splits = splits_by_fold.get(fold, ["train"])
    allowed = ok & np.isin(split, allowed_splits)
    if valid is not None:
        allowed = allowed & valid
    cal = np.sort(np.unique(dates))
    out = np.zeros((len(ev), 3))
    qev = pd.PeriodIndex(pd.to_datetime(dates[ev]), freq="Q")
    for q in sorted(set(qev)):
        rows = np.flatnonzero(qev == q)
        qs = np.datetime64(q.start_time)
        k = np.searchsorted(cal, qs)                         # phiên đầu tiên >= ngày đầu quý
        last_t = cal[k - PURGE - 1]                         # nhãn t..t+5 kết thúc trước phiên Qs
        base = allowed & (dates <= last_t)
        bd = np.sort(np.unique(dates[base]))
        n_base_dates = len(bd)
        n_in = int(np.ceil(FRAC * n_base_dates))
        inner_start, fit_end = bd[-n_in], bd[-n_in - PURGE]
        fit = np.flatnonzero(base & (dates < fit_end))
        inner = np.flatnonzero(base & (dates >= inner_start))
        assert dates[fit].max() < dates[inner].min() and dates[inner].max() < qs
        out[rows] = train_predict(F, y, cat, fit, inner, ev[rows])
        print(f"  {fold} {q}: fit {len(fit)} inner {len(inner)} pred {len(rows)}", flush=True)
    return out


def rank_mean(scores, dates):
    ranks = []
    for s in scores:
        ranks.append(pd.Series(s).groupby(dates).rank(pct=True).to_numpy())
    return np.mean(ranks, axis=0)


def main():
    meta, X = R.build("A_ob")
    y_lab = meta["label_direction"].to_numpy()
    y = np.searchsorted(R.B.CLASSES, y_lab)
    dates, exc = meta["date"].to_numpy(), meta["excess_return_5d"].to_numpy()
    Xnt = X.drop(columns=["ticker"])
    rows, prows = [], []
    for fold in R.B.FOLDS:
        fit, inner, ev = R.B.fold_split(meta, fold)
        ids = meta["sample_id"].to_numpy()[ev]
        sc, P = {}, {}
        P["S_nt"] = train_predict(Xnt, y, ["sector"], fit, inner, ev)
        P["Q_nt"] = rolling(Xnt, y, ["sector"], meta, fold, ev)
        P["Q_ob"] = rolling(X, y, ["ticker", "sector"], meta, fold, ev)
        A = pd.read_parquet(R.OUT / "preds" / f"A_ob_{fold}.parquet")
        assert A["sample_id"].tolist() == ids.tolist()
        P["A_ob"] = A[["p_flat", "p_down", "p_up"]].to_numpy()
        pt_probs = []
        for s in range(5):
            pt_preds = pd.read_parquet(H / f"preds_cls_patchtst_ob_lag1_s{s}_{fold}.parquet").set_index("sample_id")
            pt_probs.append(pt_preds.loc[ids, ["p_flat", "p_down", "p_up"]].to_numpy())
        pt = np.mean(pt_probs, axis=0)
        for k, v in P.items():
            sc[k] = v[:, 2] - v[:, 1]
        sc_pt = pt[:, 2] - pt[:, 1]
        for e, k in (("E_S", "S_nt"), ("E_Q", "Q_nt")):
            sc[e] = rank_mean([sc[k], sc_pt], dates[ev])
            P[e] = (P[k] + pt) / 2
        for k in ("S_nt", "Q_nt", "Q_ob", "E_S", "E_Q"):
            R.B.write_preds(meta, ev, P[k], sc[k], R.OUT / "preds" / f"{k}_{fold}.parquet")
            r = R.B.score(y_lab[ev], P[k], sc[k], dates[ev], exc[ev])
            r["AUC_UPDOWN"] = R.auc_s(y_lab[ev], sc[k])
            metrics = {}
            for m in ("AUC_UPDOWN", "IC", "MCC", "logloss"):
                metrics[m] = round(r[m], 5)
            rows.append({"variant": k, "fold": fold, **metrics})
            print(rows[-1], flush=True)
        for k, base in (("Q_nt", "S_nt"), ("Q_ob", "A_ob"), ("S_nt", "A_ob"), ("E_S", "A_ob"), ("E_Q", "A_ob")):
            lo, hi = R.paired_boot(y_lab[ev], dates[ev], sc[k], sc[base])
            auc_k = R.auc_s(y_lab[ev], sc[k])
            auc_base = R.auc_s(y_lab[ev], sc[base])
            prows.append({"variant": k, "vs": base, "fold": fold, "d_auc": round(auc_k - auc_base, 5),
                          "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
    pd.DataFrame(rows).to_csv(R.OUT / "rolling.csv", index=False)
    pd.DataFrame(prows).to_csv(R.OUT / "rolling_paired.csv", index=False)
    auc_df = pd.DataFrame(rows)
    t = auc_df.pivot(index="variant", columns="fold", values="AUC_UPDOWN")
    t = t[["F2023", "F2024", "Fval"]]
    t["mean"] = t.mean(1)
    print(t.round(4))
    p = pd.DataFrame(prows)
    p["ci"] = p.apply(lambda r: f"{r.d_auc:+.4f} [{r.ci_lo:+.3f};{r.ci_hi:+.3f}]", axis=1)
    q = p.pivot(index=["variant", "vs"], columns="fold", values="ci")[["F2023", "F2024", "Fval"]]
    g = p.groupby(["variant", "vs"]).d_auc
    q["mean"], q["n_better"] = g.mean().round(4), g.apply(lambda x: int((x > 0).sum()))
    print(q.to_string())


if __name__ == "__main__":
    main()
