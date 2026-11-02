"""MHc + 83 mã HOSE ngoài, đủ đặc trưng, ngành theo ICB (NHAT_KY_LAPTOP.md §40). Chấm trên 48 mã, so với MHc.

python run_mhx.py  ->  results/laptop/head1_xs/{mhx.csv, mhx_paired.csv} + preds/MHX_<fold>.parquet
"""
import json

import lightgbm as lgb
import numpy as np
import pandas as pd

import build_ext as BE
import run_mh_ext as MX
import run_multih as M
import run_xs as R

EXT = R.TASK / "data/ext_hose"
ICB = {"0500": "energy_oil_gas", "7500": "energy_oil_gas", "1300": "non_financials", "1700": "non_financials",
       "2700": "non_financials", "5700": "non_financials", "2300": "real_estate", "8600": "real_estate",
       "3500": "consumer_goods", "3700": "technology_retail", "5300": "technology_retail", "9500": "technology_retail",
       "8300": "banking", "8500": "financials", "8700": "financials"}


def ext_frame(meta, F, d):
    """Dòng mã ngoài (liquid, head1_mask = 1): đặc trưng cùng cột F, nhãn h = 1..5 theo §40."""
    e = pd.read_parquet(EXT / "ext_tokens.parquet")
    e = e[e["liquid"] & (e["head1_mask"] == 1)].reset_index(drop=True)
    e["date"] = pd.to_datetime(e["date"])
    spec = json.load(open(R.B.tokens_path("ob_lag1")[0].parent / "token_spec.json"))
    Xe = pd.DataFrame(np.nan, index=e.index, columns=F.columns)
    for g in ("tech", "trade"):
        v, m = np.stack(e[g]), np.stack(e[f"{g}_mask"])
        for j, c in enumerate(spec["groups"][g]["columns"]):
            if f"{g}.{c}" in Xe:
                Xe[f"{g}.{c}"] = np.where(m[:, j] > 0, v[:, j], np.nan)
    day = [c for c in F.columns if c.startswith(("macro.", "cal."))]
    Xe[day] = F[day].groupby(meta["date"].to_numpy()).first().reindex(e["date"].to_numpy()).to_numpy()
    icb = {s["symbol"]: s.get("icbCode2") for s in json.load(open(EXT / "symbols_all.json"))}
    sec_id = {n: i for i, n in enumerate(spec["vocab"]["sector"])}
    Xe["sector"] = pd.Categorical([sec_id[ICB.get(icb.get(t), "non_financials")] for t in e["ticker"]], categories=F["sector"].cat.categories)
    # nhãn h < 5: rx so với trung vị 48 mã, cộng dồn, trừ trung vị cộng dồn của 48 mã cùng ngày
    med_r = d.groupby("date")["r"].median()
    g48 = d.groupby("ticker")
    cal = BE.base48()["cal"]
    grids = []
    for t in e["ticker"].unique():
        raw = BE.load_raw(EXT / "raw" / f"{t}.json")
        raw = raw[raw["date"] <= cal[-1]]
        gr = BE.to_grid(raw, cal)[["date", "return"]].assign(ticker=t)
        gr["rx"] = 100 * (gr["return"].clip(-0.2, 0.2) - gr["date"].map(med_r))
        grids.append(gr)
    gr = pd.concat(grids, ignore_index=True)
    gg = gr.groupby("ticker")
    key = pd.MultiIndex.from_frame(e[["ticker", "date"]])
    L, crx48, crx = {}, 0, 0
    for k in range(1, 6):
        crx48 = crx48 + g48["rx"].shift(-k)
        crx = crx + gg["rx"].shift(-k)
        if k == 5:
            L[k] = e["label_direction"].to_numpy()
            continue
        c48 = crx48.loc[meta.index]
        ok48 = c48.notna() & (meta["head1_mask"] == 1)
        med = c48.where(ok48).groupby(meta["date"]).median()
        ex = pd.Series(crx.to_numpy(), index=pd.MultiIndex.from_frame(gr[["ticker", "date"]])).reindex(key).to_numpy()
        ex = ex - e["date"].map(med).to_numpy()
        sig = e["sigma_idio60"].to_numpy()
        lab = np.select([np.abs(ex) < M.K * sig * np.sqrt(k), ex > 0], [-1, 1], 0)
        L[k] = np.where(np.isfinite(ex) & np.isfinite(sig), lab, -9)
    return e, Xe, L


def fit_score(Xf, yf, Xi, yi, Xev):
    w = len(yf) / (3 * np.bincount(yf, minlength=3))
    P = 0
    for s in R.SEEDS:
        d_f = lgb.Dataset(Xf, yf, weight=w[yf], categorical_feature=["sector"])
        d_i = lgb.Dataset(Xi, yi, weight=w[yi], reference=d_f)
        b = lgb.train(R.PARAMS | {"seed": s}, d_f, 3000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
        P = P + b.predict(Xev, num_iteration=b.best_iteration) / len(R.SEEDS)
    return P[:, 2] - P[:, 1]


def main():
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    F = X.drop(columns=["ticker"])
    R.XS.assert_allowed(F.columns)
    d = MX.daily(meta, raw)
    sig = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "sigma_idio60"], filters=R.B.NO_TEST)
    assert sig["sample_id"].tolist() == meta["sample_id"].tolist()
    L = MX.labels(meta, d, pd.Series(sig["sigma_idio60"].to_numpy(), index=meta.index), (1, 2, 3, 4, 5), False)
    e, Xe, Le = ext_frame(meta, F, d)
    print("ext", len(e), e["ticker"].nunique(), "mã;", {h: dict(zip(*np.unique(v, return_counts=True))) for h, v in Le.items()}, flush=True)
    print("ngành mã ngoài:", Xe["sector"].value_counts().to_dict(), flush=True)
    y5, dates = meta["label_direction"].to_numpy(), meta["date"].to_numpy()
    pos = meta["date"].map({t: i for i, t in enumerate(np.sort(meta["date"].unique()))}).to_numpy()
    ed = e["date"].to_numpy()
    rows, prows = [], []
    for fold in R.B.FOLDS:
        fit0, inner0, ev = R.B.fold_split(meta, fold)
        de, ids = dates[ev], meta["sample_id"].to_numpy()[ev]
        rk = []
        for h in range(1, 6):
            ok = L[h] != -9
            fit = fit0[ok[fit0] & (pos[fit0] + h < pos[inner0].min())]
            inner = inner0[ok[inner0] & (pos[inner0] + h < pos[ev].min())]
            y = np.searchsorted(R.B.CLASSES, np.where(ok, L[h], -1))
            oke = Le[h] != -9
            ye = np.searchsorted(R.B.CLASSES, np.where(oke, Le[h], -1))
            ef = np.flatnonzero(oke & np.isin(ed, dates[fit]))
            ei = np.flatnonzero(oke & np.isin(ed, dates[inner]))
            s_ = fit_score(pd.concat([F.iloc[fit], Xe.iloc[ef]]), np.r_[y[fit], ye[ef]],
                           pd.concat([F.iloc[inner], Xe.iloc[ei]]), np.r_[y[inner], ye[ei]], F.iloc[ev])
            rk.append(pd.Series(s_).groupby(de).rank(pct=True).to_numpy())
            rows.append({"variant": f"MHX_H{h}", "fold": fold, "AUC": round(R.auc_s(y5[ev], s_), 5), "n_fit": len(fit), "n_ext_fit": len(ef),
                         "n_inner": len(inner), "n_ext_inner": len(ei)})
            print(rows[-1], flush=True)
        sc = {"MHX": np.mean(rk, 0), "MHc": pd.read_parquet(R.OUT / "preds" / f"XMH_{fold}.parquet").set_index("sample_id").loc[ids, "score"].to_numpy()}
        pd.DataFrame({"sample_id": ids, "score": sc["MHX"]}).to_parquet(R.OUT / "preds" / f"MHX_{fold}.parquet", index=False)
        for k, v in sc.items():
            rows.append({"variant": k, "fold": fold, "AUC": round(R.auc_s(y5[ev], v), 5)})
        lo, hi = R.paired_boot(y5[ev], de, sc["MHX"], sc["MHc"])
        prows.append({"variant": "MHX", "vs": "MHc", "fold": fold, "d_auc": round(R.auc_s(y5[ev], sc["MHX"]) - R.auc_s(y5[ev], sc["MHc"]), 5),
                      "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
        print(prows[-1], flush=True)
    pd.DataFrame(rows).to_csv(R.OUT / "mhx.csv", index=False)
    p = pd.DataFrame(prows)
    p.to_csv(R.OUT / "mhx_paired.csv", index=False)
    t = pd.DataFrame(rows).pivot(index="variant", columns="fold", values="AUC")[["F2023", "F2024", "Fval"]]
    t["mean"], t["min"] = t.mean(1), t.min(1)
    print(t.round(4).to_string())
    print(p.to_string(index=False))
    print("TB", round(p.d_auc.mean(), 5), "số fold tốt hơn", int((p.d_auc > 0).sum()))


if __name__ == "__main__":
    main()
