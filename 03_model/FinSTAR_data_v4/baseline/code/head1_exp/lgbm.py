"""LightGBM reference for head 1, same inputs as gbm_ref.py (tab + tech/trade/esg/media/bctc/macro/cal groups with
masked values NaN + ticker_id/sector_id categorical; no OHLCV window). Same protocol as neural.py: fit on train minus
(inner + 5-session purge), early stopping on inner, no refit on full train, val scored once. Test is never loaded.

  --head cls : multiclass (balanced class weights) for p_*, L2 regressor on excess return (clip +-20) for pred_excess
  --head reg : L2 regressor on per-date z-score (clip +-3); thresholds + temperature fit on inner (common.py)
Fixed params (no tuning): num_leaves 31, lr 0.03, min_data_in_leaf 200, feature_fraction 0.8, bagging 0.8/1,
lambda_l2 1, early stopping 100 rounds, max 3000 rounds.

    python lgbm.py --head cls reg --seeds 0 1 2 3 4
"""
import argparse
import json
import sys
import time
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

metrics = C.metrics
GROUPS = ["tech", "trade", "esg", "media", "bctc", "macro", "cal"]


def features():
    gt = pd.read_parquet(C.D / "data/finstar_train_table_v2.parquet", filters=C.NO_TEST,
                         columns=["sample_id", "tabular_safe_vector", "tabular_safe_mask"])
    tf_dir = C.D / "data/token_features_v2"
    tf = pd.read_parquet(tf_dir / "token_features.parquet", filters=C.NO_TEST,
                         columns=["sample_id", "ticker_id", "sector_id"] + GROUPS + [f"{g}_mask" for g in GROUPS])
    assert gt["sample_id"].tolist() == tf["sample_id"].tolist()
    spec = json.loads((tf_dir / "token_spec.json").read_text())
    v, m = np.stack(gt["tabular_safe_vector"]).astype(np.float32), np.stack(gt["tabular_safe_mask"])
    blocks, names = [np.where(m > 0, v, np.nan)], [f"tab_{i}" for i in range(v.shape[1])]
    for g in GROUPS:
        v, m = np.stack(tf[g]).astype(np.float32), np.stack(tf[f"{g}_mask"])
        blocks.append(np.where(m > 0, v, np.nan))
        names += [f"{g}_{c}" for c in spec["groups"][g]["columns"]]
    blocks.append(tf[["ticker_id", "sector_id"]].to_numpy(np.float32))
    names += ["ticker_id", "sector_id"]
    return gt["sample_id"].to_numpy(), np.concatenate(blocks, 1), names


def params(seed, **kw):
    return dict(num_leaves=31, learning_rate=0.03, min_data_in_leaf=200, feature_fraction=0.8, bagging_fraction=0.8,
                bagging_freq=1, lambda_l2=1.0, seed=seed, verbose=-1, num_threads=8, **kw)


def train(p, Xf, yf, Xi, yi, names, wf=None, wi=None):
    cat = ["ticker_id", "sector_id"]
    dtr = lgb.Dataset(Xf, yf, weight=wf, feature_name=names, categorical_feature=cat, free_raw_data=False)
    din = lgb.Dataset(Xi, yi, weight=wi, reference=dtr, categorical_feature=cat)
    return lgb.train(p, dtr, num_boost_round=3000, valid_sets=[din],
                     callbacks=[lgb.early_stopping(100, verbose=False)])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--head", nargs="+", default=["cls", "reg"], choices=["cls", "reg"])
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--n-boot", type=int, default=1000)
    a = ap.parse_args()
    meta = C.load_meta()
    sid, X, names = features()
    assert (sid == meta["sample_id"].to_numpy()).all()
    fit, inner, val = C.inner_split(meta)
    y = meta["label_direction"].to_numpy()
    yi = np.searchsorted(metrics.CLASSES, y)  # 0 FLAT, 1 DOWN, 2 UP
    r = np.clip(meta["excess_return_5d"].to_numpy(np.float32), -20, 20)
    z = C.z_target(meta)
    dates, exc = meta["date"].to_numpy(), meta["excess_return_5d"].to_numpy()
    freq = np.bincount(yi[fit], minlength=3)
    cw = freq.sum() / (3 * freq)
    labels = C.labels()
    print(f"{X.shape[1]} features; fit {len(fit)}, inner {len(inner)}, val {len(val)}", flush=True)
    for head in a.head:
        for seed in a.seeds:
            t0 = time.time()
            info = {}
            if head == "cls":
                clf = train(params(seed, objective="multiclass", num_class=3), X[fit], yi[fit], X[inner], yi[inner],
                            names, cw[yi[fit]], cw[yi[inner]])
                reg = train(params(seed, objective="regression"), X[fit], r[fit], X[inner], r[inner], names)
                pr = []
                for ix in (inner, val):
                    P = clf.predict(X[ix], num_iteration=clf.best_iteration)
                    pr.append(pd.DataFrame({"sample_id": sid[ix], "p_flat": P[:, 0], "p_down": P[:, 1],
                                            "p_up": P[:, 2],
                                            "pred_excess": reg.predict(X[ix], num_iteration=reg.best_iteration)}))
                p_in, p_va = pr
                info = {"clf_iters": clf.best_iteration, "reg_iters": reg.best_iteration}
            else:
                reg = train(params(seed, objective="regression"), X[fit], z[fit], X[inner], z[inner], names)
                s_in = reg.predict(X[inner], num_iteration=reg.best_iteration)
                s_va = reg.predict(X[val], num_iteration=reg.best_iteration)
                p_in, p_va, info = C.score_to_preds(sid[inner], s_in, y[inner], sid[val], s_va)
                info["reg_iters"] = reg.best_iteration
            tag = f"{head}_lgbm_s{seed}"
            C.save(p_in, tag, "inner")
            C.save(p_va, tag, "val")
            res = metrics.evaluate(p_va, labels, "val", a.n_boot)
            al = res["all"]
            inner_mcc = C.mcc(y[inner], metrics.CLASSES[p_in[metrics.PROB_COLS].to_numpy().argmax(1)])
            inner_ic = C.daily_ic(dates[inner], p_in["pred_excess"].to_numpy(), exc[inner])
            res["run"] = {"encoder": "lgbm", "head": head, "seed": seed, "inner_mcc": inner_mcc,
                          "inner_ic": inner_ic, **info}
            res["run"]["secs"] = round(time.time() - t0, 1)
            (C.OUT / f"metrics_{tag}_val.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
            secs = res["run"]["secs"]
            print(f"{tag}: {info}, inner MCC {inner_mcc:+.4f} IC {inner_ic:+.4f} | val MCC {al['mcc']['value']:+.4f} "
                  f"F1 {al['macro_f1']['value']:.4f} IC {al['ic_mean_daily']['value']:+.4f} ({secs:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
