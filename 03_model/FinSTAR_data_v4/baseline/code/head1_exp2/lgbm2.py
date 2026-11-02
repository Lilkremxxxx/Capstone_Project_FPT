"""LightGBM for head 1 v2 on a fold (see common2.py); inputs and fixed params as head1_exp/lgbm.py.

  --head cls          : multiclass (balanced weights), early stop on inner multi_logloss (100 rounds);
                        L2 regressor on excess (clip +-20) for pred_excess, early stop on inner l2
  --head rawreg_l2    : regressor on raw excess_return_5d clipped +-15, objective l2
  --head rawreg_huber : same, objective huber (alpha = delta = 2)
For rawreg: 1500 rounds, inner predictions at checkpoints; A1 = iteration with best inner MCC at fixed +-1 pp,
A2 = iteration with best inner MCC with two thresholds fit on inner. Probabilities: softmax-distance, T on inner.
Variant no_macro drops the 23 macro_* columns.

    python lgbm2.py --fold F2023 F2024 Fval --head cls --variant plain
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "head1_exp"))
import common2 as K  # noqa: E402
from lgbm import features, train  # noqa: E402
from lgbm import params as _params  # noqa: E402


def params(seed, **kw):
    p = _params(seed, **kw)
    p["num_threads"] = 6
    return p
import lightgbm as lgb  # noqa: E402

C, metrics = K.C, K.metrics
CHECKPOINTS = [5, 10, 15] + list(range(20, 1000, 20)) + list(range(1000, 3001, 50))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fold", nargs="+", default=["Fval"], choices=K.FOLDS)
    ap.add_argument("--head", nargs="+", default=["cls"], choices=["cls", "rawreg_l2", "rawreg_huber"])
    ap.add_argument("--variant", default="plain", choices=["plain", "no_macro"])
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--n-boot", type=int, default=1000)
    a = ap.parse_args()
    meta = C.load_meta()
    sid, X, names = features()
    assert (sid == meta["sample_id"].to_numpy()).all()
    if a.variant == "no_macro":
        keep = [i for i, n in enumerate(names) if not n.startswith("macro_")]
        X, names = X[:, keep], [names[i] for i in keep]
    vt = "" if a.variant == "plain" else f"_{a.variant}"
    y = meta["label_direction"].to_numpy()
    yi = np.searchsorted(metrics.CLASSES, y)
    exc = meta["excess_return_5d"].to_numpy()
    r20 = np.clip(exc.astype(np.float32), -20, 20)
    r15 = np.clip(exc.astype(np.float32), -15, 15)
    dates = meta["date"].to_numpy()
    print(f"{X.shape[1]} features ({a.variant})", flush=True)
    for fold in a.fold:
        fit, inner, ev = K.fold_split(meta, fold)
        print(K.describe(meta, (fit, inner, ev), fold), flush=True)
        labels = K.fold_labels(meta, (fit, inner, ev))
        freq = np.bincount(yi[fit], minlength=3)
        cw = freq.sum() / (3 * freq)
        for head in a.head:
            for seed in a.seeds:
                t0 = time.time()
                outs = []
                if head == "cls":
                    clf = train(params(seed, objective="multiclass", num_class=3), X[fit], yi[fit], X[inner],
                                yi[inner], names, cw[yi[fit]], cw[yi[inner]])
                    reg = train(params(seed, objective="regression"), X[fit], r20[fit], X[inner], r20[inner], names)
                    pr = []
                    for ix in (inner, ev):
                        P = clf.predict(X[ix], num_iteration=clf.best_iteration)
                        pr.append(pd.DataFrame({"sample_id": sid[ix], "p_flat": P[:, 0], "p_down": P[:, 1],
                                                "p_up": P[:, 2],
                                                "pred_excess": reg.predict(X[ix], num_iteration=reg.best_iteration)}))
                    outs.append(("cls", pr[0], pr[1], {"clf_iters": clf.best_iteration,
                                                       "reg_iters": reg.best_iteration}))
                else:
                    obj = {"objective": "huber", "alpha": 2.0} if head == "rawreg_huber" else {"objective": "regression"}
                    dtr = lgb.Dataset(X[fit], r15[fit], feature_name=names, categorical_feature=["ticker_id", "sector_id"])
                    bst = lgb.train(params(seed, **obj), dtr, num_boost_round=CHECKPOINTS[-1])
                    best = {"A1": (-np.inf, 0), "A2": (-np.inf, 0)}
                    for it in CHECKPOINTS:
                        s = bst.predict(X[inner], num_iteration=it)
                        for c, v in (("A1", K.mcc_A1(s, y[inner])), ("A2", C.fit_thresholds(s, y[inner])[2])):
                            if v > best[c][0]:
                                best[c] = (v, it)
                    for c in ("A1", "A2"):
                        it = best[c][1]
                        s_in, s_ev = bst.predict(X[inner], num_iteration=it), bst.predict(X[ev], num_iteration=it)
                        fn = K.preds_A1 if c == "A1" else C.score_to_preds
                        p_in, p_ev, info = fn(sid[inner], s_in, y[inner], sid[ev], s_ev)
                        info["reg_iters"] = it
                        outs.append((f"rawreg{c}{head[6:]}", p_in, p_ev, info))
                secs = round(time.time() - t0, 1)
                for hname, p_in, p_ev, info in outs:
                    tag = f"{hname}_lgbm{vt}_s{seed}"
                    K.save(p_in, fold, tag, "inner")
                    K.save(p_ev, fold, tag, "eval")
                    res = metrics.evaluate(p_ev, labels, "eval", a.n_boot)
                    al = res["all"]
                    inner_mcc = C.mcc(y[inner], metrics.CLASSES[p_in[metrics.PROB_COLS].to_numpy().argmax(1)])
                    inner_ic = C.daily_ic(dates[inner], p_in["pred_excess"].to_numpy(), exc[inner])
                    res["run"] = {"fold": fold, "encoder": "lgbm", "head": hname, "variant": a.variant, "seed": seed,
                                  "inner_mcc": inner_mcc, "inner_ic": inner_ic, "secs": secs, **info}
                    (K.out_dir(fold) / f"metrics_{tag}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
                    print(f"{fold} {tag}: {info} inner MCC {inner_mcc:+.4f} IC {inner_ic:+.4f} | eval MCC "
                          f"{al['mcc']['value']:+.4f} F1 {al['macro_f1']['value']:.4f} "
                          f"IC {al['ic_mean_daily']['value']:+.4f} ({secs:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
