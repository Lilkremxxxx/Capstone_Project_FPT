"""Thử nhanh thêm mã HOSE chỉ để train head 1 (NHAT_KY_LAPTOP.md §15): P48 (48 mã) vs PX (48 mã + mã ngoài).
Đặc trưng rút gọn R = tech + trade + macro + cal (ob_lag1), cùng LightGBM/fold/seed như run_xs; chấm trên dòng chấm của 48 mã.
Mã ngoài chỉ vào fit/inner theo đúng ngày của fold, khi head1_mask = 1 và ADV20 ≥ phân vị 25% của 48 mã cùng ngày.

python run_ext.py  ->  results/laptop/head1_xs/{summary_ext.csv, paired_ext.csv} + preds/{P48,PX}_<fold>.parquet
"""
import os
import time

import lightgbm as lgb
import numpy as np
import pandas as pd

import run_xs as R

EXT = os.environ.get("EXT_TOKENS", R.TASK / "data/ext_hose/ext_tokens.parquet")
OUT_SUM, OUT_PAIR = R.OUT / "summary_ext.csv", R.OUT / "paired_ext.csv"
GROUPS = ("tech", "trade", "macro", "cal")


def frames():
    meta, X, raw, sector, src = R.load_all("ob_lag1")
    cols = [c for c in X if c.split(".")[0] in GROUPS]
    F48 = X[cols]
    e = pd.read_parquet(EXT)
    e = e[e["liquid"] & (e["head1_mask"] == 1)].reset_index(drop=True)
    spec = __import__("json").load(open(R.B.tokens_path("ob_lag1")[0].parent / "token_spec.json"))["groups"]
    Xe = {}
    for g in ("tech", "trade"):
        v, m = np.stack(e[g]), np.stack(e[f"{g}_mask"])
        for j, c in enumerate(spec[g]["columns"]):
            Xe[f"{g}.{c}"] = np.where(m[:, j] > 0, v[:, j], np.nan)
    Xe = pd.DataFrame(Xe)
    day = F48[[c for c in cols if c.startswith(("macro.", "cal."))]].groupby(meta["date"].to_numpy()).first()
    e["date"] = pd.to_datetime(e["date"])
    Xe = pd.concat([Xe, day.reindex(e["date"].to_numpy()).reset_index(drop=True)], axis=1)[cols]
    return meta, F48, e, Xe


def main():
    meta, F48, e, Xe = frames()
    R.XS.assert_allowed(F48.columns)
    y_lab = meta["label_direction"].to_numpy()
    y = np.searchsorted(R.B.CLASSES, y_lab)
    ye = np.searchsorted(R.B.CLASSES, e["label_direction"].to_numpy())
    dates, exc = meta["date"].to_numpy(), meta["excess_return_5d"].to_numpy()
    print("ext rows", len(e), "tickers", e["ticker"].nunique(), flush=True)
    for name in ("P48", "PX"):
        for fold in R.B.FOLDS:
            fit, inner, ev = R.B.fold_split(meta, fold)
            Xf, yf, Xi, yi = F48.iloc[fit], y[fit], F48.iloc[inner], y[inner]
            n_ext = (0, 0)
            if name == "PX":
                ef = np.flatnonzero(e["date"].isin(set(dates[fit])).to_numpy())
                ei = np.flatnonzero(e["date"].isin(set(dates[inner])).to_numpy())
                Xf, yf = pd.concat([Xf, Xe.iloc[ef]]), np.r_[yf, ye[ef]]
                Xi, yi = pd.concat([Xi, Xe.iloc[ei]]), np.r_[yi, ye[ei]]
                n_ext = (len(ef), len(ei))
            w = len(yf) / (3 * np.bincount(yf, minlength=3))
            t0, P, iters = time.time(), 0, []
            for s in R.SEEDS:
                d_f = lgb.Dataset(Xf, yf, weight=w[yf])
                d_i = lgb.Dataset(Xi, yi, weight=w[yi], reference=d_f)
                b = lgb.train(R.PARAMS | {"seed": s}, d_f, 3000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
                P = P + b.predict(F48.iloc[ev], num_iteration=b.best_iteration) / len(R.SEEDS)
                iters.append(b.best_iteration)
            sc = P[:, 2] - P[:, 1]
            R.B.write_preds(meta, ev, P, sc, R.OUT / "preds" / f"{name}_{fold}.parquet")
            r = R.B.score(y_lab[ev], P, sc, dates[ev], exc[ev])
            row = {"variant": name, "fold": fold, "n_feat": F48.shape[1], **{k: round(v, 5) for k, v in r.items()},
                   "pred_flat": round(float((P.argmax(1) == 0).mean()), 3), "iters": "/".join(map(str, iters)),
                   "n_eval": len(ev), "runtime_s": round(time.time() - t0, 1), "n_ext_fit": n_ext[0], "n_ext_inner": n_ext[1]}
            pd.DataFrame([row]).to_csv(OUT_SUM, mode="a", header=not OUT_SUM.exists(), index=False)
            print(row, flush=True)
            if name == "PX":
                A = pd.read_parquet(R.OUT / "preds" / f"P48_{fold}.parquet")
                sa = A["pred_excess"].to_numpy()
                lo, hi = R.paired_boot(y_lab[ev], dates[ev], sc, sa)
                prow = {"variant": name, "vs": "P48", "fold": fold, "d_auc": round(r["AUC_UPDOWN"] - R.auc_s(y_lab[ev], sa), 5),
                        "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)}
                pd.DataFrame([prow]).to_csv(OUT_PAIR, mode="a", header=not OUT_PAIR.exists(), index=False)
                print(prow, flush=True)


if __name__ == "__main__":
    main()
