"""DoubleEnsemble (Zhang và cs. 2020, theo qlib.contrib.model.double_ensemble) cho LightGBM trong MH (NHAT_KY_LAPTOP.md §35).

python run_double_ens.py  ->  results/laptop/head1_xs/{double_ens.csv, double_ens_paired.csv} + preds/DE_MH_<fold>.parquet
"""
import lightgbm as lgb
import numpy as np
import pandas as pd

import run_mh_ext as MX
import run_xs as R

N_MODELS, BINS_SR, BINS_FS, DECAY, N_CKPT = 6, 10, 5, 0.5, 20
RATIOS = (0.8, 0.7, 0.6, 0.5, 0.4)


def ce(P, y):
    return -np.log(np.clip(P[np.arange(len(y)), y], 1e-12, None))


def train_one(F, y, w, fit, inner, cols, seed):
    d_f = lgb.Dataset(F.iloc[fit][cols], y[fit], weight=w, categorical_feature=[c for c in ("sector",) if c in cols])
    d_i = lgb.Dataset(F.iloc[inner][cols], y[inner], reference=d_f)
    return lgb.train(R.PARAMS | {"seed": seed}, d_f, 3000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])


def sample_reweight(b, Ffit, yfit, ens_loss, k):
    n_it = max(b.best_iteration, 2)
    its = np.unique(np.linspace(1, n_it, N_CKPT).astype(int))
    curve = np.stack([ce(b.predict(Ffit, num_iteration=i), yfit) for i in its], 1)
    curve = pd.DataFrame(curve).rank(axis=0, pct=True)
    m = max(1, int(0.1 * curve.shape[1]))
    l_start, l_end = curve.iloc[:, :m].mean(1), curve.iloc[:, -m:].mean(1)
    h = pd.Series(-ens_loss).rank(pct=True).to_numpy() + (l_end / l_start).rank(pct=True).to_numpy()
    bins = pd.cut(h, BINS_SR, labels=False)
    w = np.zeros(len(h))
    for j in np.unique(bins):
        sel = bins == j
        w[sel] = 1.0 / (DECAY ** k * h[sel].mean() + 0.1)
    return w


def feature_select(b, Ffit, yfit, cols, rng):
    base = ce(b.predict(Ffit[cols], num_iteration=b.best_iteration), yfit)
    g = {}
    for c in cols:
        Fs = Ffit[cols].copy()
        Fs[c] = rng.permutation(Fs[c].to_numpy())
        if c == "sector":
            Fs[c] = pd.Categorical(Fs[c], categories=Ffit[c].cat.categories)
        diff = ce(b.predict(Fs, num_iteration=b.best_iteration), yfit) - base
        g[c] = diff.mean() / (diff.std() + 1e-12)
    g = pd.Series(g).sort_values(ascending=False)
    bins = pd.cut(g.rank(ascending=False, method="first"), BINS_FS, labels=False)
    keep = []
    for j, ratio in enumerate(RATIOS):
        cs = g.index[bins == j].tolist()
        n = max(1, int(np.ceil(ratio * len(cs)))) if cs else 0
        keep += list(rng.choice(cs, n, replace=False)) if n else []
    return [c for c in Ffit.columns if c in keep]


def double_ensemble(F, y, fit, inner, ev, seed):
    rng = np.random.default_rng(seed)
    cw = len(fit) / (3 * np.bincount(y[fit], minlength=3))
    yfit, Ffit = y[fit], F.iloc[fit]
    cols, w_sr, preds, ens_fit = list(F.columns), np.ones(len(fit)), [], 0
    for k in range(N_MODELS):
        b = train_one(F, y, cw[yfit] * w_sr, fit, inner, cols, seed)
        preds.append(b.predict(F.iloc[ev][cols], num_iteration=b.best_iteration))
        ens_fit = ens_fit + (b.predict(Ffit[cols], num_iteration=b.best_iteration) - ens_fit) / (k + 1)   # TB chạy
        if k == N_MODELS - 1:
            break
        w_sr = sample_reweight(b, Ffit[cols], yfit, ce(ens_fit, yfit), k + 1)
        cols = feature_select(b, Ffit, yfit, cols, rng)
    return np.mean(preds, 0)


def main():
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    F = X.drop(columns=["ticker"])
    R.XS.assert_allowed(F.columns)
    sig = pd.read_parquet(R.B.PARQUET, columns=["sigma_idio60"], filters=R.B.NO_TEST)["sigma_idio60"]
    sig.index = meta.index
    L = MX.labels(meta, MX.daily(meta, raw), sig, (1, 2, 3, 4, 5), False)
    y5 = meta["label_direction"].to_numpy()
    dates = meta["date"].to_numpy()
    pos = meta["date"].map({t: i for i, t in enumerate(np.sort(meta["date"].unique()))}).to_numpy()
    rows, prows = [], []
    for fold in R.B.FOLDS:
        fit0, inner0, ev = R.B.fold_split(meta, fold)
        ids, de = meta["sample_id"].to_numpy()[ev], dates[ev]
        ranks, sc = [], {}
        for h, yl in L.items():
            ok = yl != -9
            fit = fit0[ok[fit0] & (pos[fit0] + h < pos[inner0].min())]
            inner = inner0[ok[inner0] & (pos[inner0] + h < pos[ev].min())]
            y = np.searchsorted(R.B.CLASSES, np.where(ok, yl, -1))
            P = np.mean([double_ensemble(F, y, fit, inner, ev, s) for s in R.SEEDS], 0)
            s_ = P[:, 2] - P[:, 1]
            if h == 5:
                sc["DE_H5"] = s_
            ranks.append(pd.Series(s_).groupby(de).rank(pct=True).to_numpy())
            rows.append({"variant": f"DE_H{h}", "fold": fold, "AUC": round(R.auc_s(y5[ev], s_), 5)})
            print(rows[-1], flush=True)
        sc["DE_MH"] = np.mean(ranks, 0)
        sc["MHc"] = pd.read_parquet(R.OUT / "preds" / f"XMH_{fold}.parquet").set_index("sample_id").loc[ids, "score"].to_numpy()
        s = pd.read_parquet(R.OUT / "preds" / f"S_nt_{fold}.parquet").set_index("sample_id").loc[ids]
        sc["S_nt"] = (s["p_up"] - s["p_down"]).to_numpy()
        pd.DataFrame({"sample_id": ids, "score": sc["DE_MH"]}).to_parquet(R.OUT / "preds" / f"DE_MH_{fold}.parquet", index=False)
        for k in ("DE_MH", "MHc", "S_nt", "DE_H5"):
            rows.append({"variant": k, "fold": fold, "AUC": round(R.auc_s(y5[ev], sc[k]), 5)})
        for k, base in (("DE_H5", "S_nt"), ("DE_MH", "MHc")):
            lo, hi = R.paired_boot(y5[ev], de, sc[k], sc[base])
            prows.append({"variant": k, "vs": base, "fold": fold, "d_auc": round(R.auc_s(y5[ev], sc[k]) - R.auc_s(y5[ev], sc[base]), 5),
                          "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
            print(prows[-1], flush=True)
    pd.DataFrame(rows).to_csv(R.OUT / "double_ens.csv", index=False)
    p = pd.DataFrame(prows)
    p.to_csv(R.OUT / "double_ens_paired.csv", index=False)
    t = pd.DataFrame(rows).drop_duplicates(["variant", "fold"]).pivot(index="variant", columns="fold", values="AUC")[["F2023", "F2024", "Fval"]]
    t["mean"], t["min"] = t.mean(1), t.min(1)
    print(t.round(4).to_string())
    print(p.to_string(index=False))
    print(p.groupby("variant").d_auc.agg(mean="mean", n_better=lambda x: int((x > 0).sum())))


if __name__ == "__main__":
    main()
