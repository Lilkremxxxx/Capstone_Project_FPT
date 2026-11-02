"""Top-2 configs of the bakeoff (task.md Viec 1 step 3): rank (head, encoder, variant) by the 3-fold mean of the
seed-mean AUC UP/DOWN (rounded to 3 decimals), ties by IC; run seeds 3-4 (seeds 0-2 reused, same code), average the
5 seeds' logits, fit a softmax temperature on inner (log-loss), score eval once.

    python top2.py            # rank, train missing seeds, ensemble
    python top2.py --rank-only
"""
import argparse
import json
import subprocess
import sys

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar

import bakeoff as B

SEEDS = [0, 1, 2, 3, 4]


def rank(df):
    ok = df[(df["status"] == "ok") & df["seed"].astype(str).isin(["0", "1", "2"])]
    g = ok.groupby(["head", "encoder", "variant", "fold"])[["AUC_UPDOWN", "IC", "MCC", "logloss"]].mean()
    n = ok.groupby(["head", "encoder", "variant"]).size().rename("n_runs")
    m = g.groupby(["head", "encoder", "variant"]).mean().join(n)
    m["auc3"] = m["AUC_UPDOWN"].round(3)
    return m.sort_values(["auc3", "IC"], ascending=False)


def nll(L, y, T):
    P = B.softmax(L / T)
    return -np.mean(np.log(np.clip(P[np.arange(len(y)), y], 1e-12, 1)))


def ensemble(head, enc, variant, fold, meta):
    y_lab = meta["label_direction"].to_numpy()
    exc, dates = meta["excess_return_5d"].to_numpy(), meta["date"].to_numpy()
    zs = [np.load(B.OUT / "logits" / f"{B.tag_of(head, enc, variant, s)}_{fold}.npz") for s in SEEDS]
    inner, ev = zs[0]["inner_idx"], zs[0]["eval_idx"]
    assert all((z["inner_idx"] == inner).all() and (z["eval_idx"] == ev).all() for z in zs)
    Li = np.mean([z["inner"] for z in zs], 0)
    Le = np.mean([z["eval"] for z in zs], 0)
    yi = np.searchsorted(B.CLASSES, y_lab[inner])
    T = float(minimize_scalar(lambda t: nll(Li[:, :3], yi, t), bounds=(0.05, 20), method="bounded").x)
    rows = []
    for name, t in (("ens5", 1.0), ("ens5T", T)):
        P_in, P_ev = B.softmax(Li[:, :3] / t), B.softmax(Le[:, :3] / t)
        tag = f"{head}_{enc}_{variant}_{name}"
        B.write_preds(meta, ev, P_ev, Le[:, 3], B.OUT / f"preds_{tag}_{fold}.parquet")
        B.write_preds(meta, inner, P_in, Li[:, 3], B.OUT / "inner" / f"preds_{tag}_{fold}_inner.parquet")
        res = {"status": "ok", "model": f"{head}_{enc}", "encoder": enc, "head": head, "variant": variant,
               "fold": fold, "seed": name, "temperature": t, "n_inner": len(inner), "n_eval": len(ev),
               **B.score(y_lab[ev], P_ev, Le[:, 3], dates[ev], exc[ev]),
               **{f"inner_{k}": v for k, v in B.score(y_lab[inner], P_in, Li[:, 3], dates[inner], exc[inner]).items()}}
        (B.OUT / "runs" / f"{tag}_{fold}.json").write_text(json.dumps(res, indent=1))
        rows.append(res)
        print(f"{fold} {tag}: T {t:.3f} | MCC {res['MCC']:+.4f} AUC {res['AUC_UPDOWN']:.4f} IC {res['IC']:+.4f} "
              f"LL {res['logloss']:.4f} (inner LL {res['inner_logloss']:.4f})", flush=True)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rank-only", action="store_true")
    a = ap.parse_args()
    df = B.write_summary()
    r = rank(df)
    print(r.round(4).to_string(), flush=True)
    r.round(5).to_csv(B.OUT / "ranking_3fold.csv")
    if a.rank_only:
        return
    top = list(r.index[:2])
    (B.OUT / "top2.json").write_text(json.dumps([dict(zip(["head", "encoder", "variant"], t)) for t in top]))
    for head, enc, variant in top:
        subprocess.run([sys.executable, str(B.HERE / "bakeoff.py"), "--head", head, "--encoder", enc,
                        "--variant", variant, "--seeds", *map(str, SEEDS)], check=True)
    meta, _ = B.load_table()
    for head, enc, variant in top:
        for fold in B.FOLDS:
            ensemble(head, enc, variant, fold, meta)
    B.write_summary()


if __name__ == "__main__":
    main()
