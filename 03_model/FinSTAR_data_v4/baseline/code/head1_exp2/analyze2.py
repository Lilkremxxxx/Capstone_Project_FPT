"""Aggregate head-1 v2 runs. Any choice ("best") uses inner metrics only.
    python analyze2.py ideaA | baseline | ideaB
"""
import glob
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common2 as K  # noqa: E402

C, metrics, ROOT = K.C, K.metrics, K.ROOT
ENCS = ["groups_only", "gru", "itransformer"]
SEEDS = [0, 1, 2, 3, 4]
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 40)
pd.set_option("display.max_rows", 400)
META = C.load_meta()
IDX = {f: K.fold_split(META, f) for f in K.FOLDS}
_LAB = {}


def LAB(fold):
    if fold not in _LAB:
        _LAB[fold] = K.fold_labels(META, IDX[fold])
    return _LAB[fold]


def P(fold, tag, part="eval"):
    return pd.read_parquet(ROOT / fold / f"preds_{tag}_{part}.parquet")


def runs(fold):
    rows = []
    for f in glob.glob(str(ROOT / fold / "metrics_*_s[0-9].json")):
        j = json.loads(Path(f).read_text())
        al, ru = j["all"], j["run"]
        model = ru["head"] + "|" + ru["encoder"] + ("" if ru["variant"] == "plain" else "|" + ru["variant"])
        tag = Path(f).stem[len("metrics_"):]
        p = P(fold, tag)
        flat = (p[metrics.PROB_COLS].to_numpy().argmax(1) == 0).mean()
        rows.append({"fold": fold, "model": model, "tag": tag, "seed": ru["seed"],
                     "ep": ru.get("best_epoch", ru.get("clf_iters", ru.get("reg_iters"))),
                     "inner_mcc": ru["inner_mcc"], "inner_ic": ru["inner_ic"],
                     "mcc": al["mcc"]["value"], "f1": al["macro_f1"]["value"], "ic": al["ic_mean_daily"]["value"],
                     "pred_flat": flat, "t_lo": ru.get("t_lo"), "t_hi": ru.get("t_hi")})
    return pd.DataFrame(rows).sort_values(["model", "seed"]).reset_index(drop=True)


def inner_cf_mcc(fold, tag):
    """Cross-fitted inner MCC for score+threshold models: thresholds fit on one half of inner dates, applied to the
    other half (both ways). Removes the in-sample threshold optimism of inner_mcc for A2 variants."""
    _, inner, _ = IDX[fold]
    p = P(fold, tag, "inner").set_index("sample_id").loc[META["sample_id"].to_numpy()[inner]]
    s, y, d = p["pred_excess"].to_numpy(), META["label_direction"].to_numpy()[inner], META["date"].to_numpy()[inner]
    ud = np.sort(np.unique(d))
    h = d < ud[len(ud) // 2]
    yhat = np.empty(len(y), int)
    for a, b in ((h, ~h), (~h, h)):
        t_lo, t_hi, _ = C.fit_thresholds(s[a], y[a])
        yhat[b] = C.classes_from_thresholds(s[b], t_lo, t_hi)
    return C.mcc(y, yhat)


def agg(df):
    g = df.groupby("model", sort=False)
    def mm(c, nd=3):
        return g[c].apply(lambda x: f"{x.mean():.{nd}f} [{x.min():.{nd}f}; {x.max():.{nd}f}]")
    out = pd.DataFrame({"n": g.size(), "mcc": mm("mcc"), "f1": mm("f1"), "ic": mm("ic"),
                        "mcc_mean": g["mcc"].mean().round(4), "ic_mean": g["ic"].mean().round(4),
                        "inner_mcc": g["inner_mcc"].mean().round(4), "inner_ic": g["inner_ic"].mean().round(4),
                        "pred_flat": g["pred_flat"].mean().round(3),
                        "ep": g["ep"].apply(lambda x: "/".join(str(int(v)) for v in x if v == v))})
    return out


def ens(fold, tags, part="eval"):
    ps = [P(fold, t, part).sort_values("sample_id").reset_index(drop=True) for t in tags]
    out = ps[0][["sample_id"]].copy()
    for c in metrics.PROB_COLS + ["pred_excess"]:
        out[c] = np.mean([p[c].to_numpy() for p in ps], 0)
    return out


def score(fold, p):
    al = metrics.evaluate(p, LAB(fold), "eval", 1000)["all"]
    return {k: al[k] for k in ("mcc", "macro_f1", "ic_mean_daily")}


def pair(fold, pm, pb, label):
    r = metrics.evaluate(pm, LAB(fold), "eval", 1000, baseline=pb)["all"]["minus_baseline"]
    row = {"fold": fold, "comparison": label}
    for k, short in (("mcc", "mcc"), ("macro_f1", "f1"), ("ic_mean_daily", "ic")):
        row[f"d_{short}"], row[f"{short}_lo"], row[f"{short}_hi"] = r[k]["value"], r[k]["lo"], r[k]["hi"]
        row[f"{short}_x0"] = "+" if r[k]["lo"] > 0 else ("-" if r[k]["hi"] < 0 else "")
    return row


def count(pr):
    return pr.groupby("comparison", sort=False).agg(
        n=("d_mcc", "size"), d_mcc=("d_mcc", "mean"), mcc_pos=("mcc_x0", lambda x: (x == "+").sum()),
        mcc_neg=("mcc_x0", lambda x: (x == "-").sum()), d_f1=("d_f1", "mean"),
        f1_pos=("f1_x0", lambda x: (x == "+").sum()), f1_neg=("f1_x0", lambda x: (x == "-").sum()),
        d_ic=("d_ic", "mean"), ic_pos=("ic_x0", lambda x: (x == "+").sum()),
        ic_neg=("ic_x0", lambda x: (x == "-").sum())).round(4)


def tags_of(df, model):
    return df[df.model == model].sort_values("seed")["tag"].tolist()


def ens_row(fold, df, model):
    t = tags_of(df, model)
    sc = score(fold, ens(fold, t))
    pi = ens(fold, t, "inner")
    _, inner, _ = IDX[fold]
    pi = pi.set_index("sample_id").loc[META["sample_id"].to_numpy()[inner]]
    imcc = C.mcc(META["label_direction"].to_numpy()[inner], metrics.CLASSES[pi[metrics.PROB_COLS].to_numpy().argmax(1)])
    return {"model": model, "n_seeds": len(t), "ens_mcc": sc["mcc"]["value"], "ens_mcc_lo": sc["mcc"]["lo"],
            "ens_mcc_hi": sc["mcc"]["hi"], "ens_f1": sc["macro_f1"]["value"], "ens_ic": sc["ic_mean_daily"]["value"],
            "ens_ic_lo": sc["ic_mean_daily"]["lo"], "ens_ic_hi": sc["ic_mean_daily"]["hi"], "ens_inner_mcc": round(imcc, 4)}


IDEA_A = ([f"{h}|{e}" for h in ("cls_heavy", "rawregA1", "rawregA2") for e in ENCS] +
          [f"rawreg{a}_{o}|lgbm" for a in ("A1", "A2") for o in ("l2", "huber")])


def ideaA():
    f = "Fval"
    df = runs(f)
    df["inner_mcc_sel"] = [inner_cf_mcc(f, t) if "rawregA2" in t else m for t, m in zip(df.tag, df.inner_mcc)]
    df.to_csv(ROOT / "ideaA_runs.csv", index=False)
    a = agg(df)
    a["inner_mcc_sel"] = df.groupby("model")["inner_mcc_sel"].mean().round(4)
    thr = df[df.model.str.contains("rawregA2")].groupby("model")[["t_lo", "t_hi"]].mean().round(2)
    a = a.join(thr)
    print(a.to_string())
    a.to_csv(ROOT / "ideaA_aggregate.csv")
    rows = []
    for e in ENCS:
        for h in ("rawregA1", "rawregA2", "cls_heavy"):
            for s in SEEDS:
                rows.append({**pair(f, P(f, f"{h}_{e}_s{s}"), P(f, f"cls_{e}_s{s}"), f"{h} - cls, {e}"), "seed": s})
    for h in ("rawregA1_l2", "rawregA2_l2", "rawregA1_huber", "rawregA2_huber"):
        for s in SEEDS:
            rows.append({**pair(f, P(f, f"{h}_lgbm_s{s}"), P(f, f"cls_lgbm_s{s}"), f"{h} - cls, lgbm"), "seed": s})
    cand = a.loc[[m for m in IDEA_A if m in a.index]]
    best = cand["inner_mcc_sel"].idxmax()
    print("Idea A candidates by inner MCC (cross-fitted for A2):\n", cand["inner_mcc_sel"].sort_values(ascending=False))
    print("BEST IDEA A (inner):", best)
    bh, be = best.split("|")
    for s in SEEDS:
        rows.append({**pair(f, P(f, f"{bh}_{be}_s{s}"), P(f, f"cls_lgbm_s{s}"), f"best A {best} - cls lgbm"), "seed": s})
    pr = pd.DataFrame(rows)
    pr.to_csv(ROOT / "ideaA_paired.csv", index=False)
    cs = count(pr)
    print(cs.to_string())
    cs.to_csv(ROOT / "ideaA_paired_summary.csv")
    # ensembles
    er = pd.DataFrame([ens_row(f, df, m) for m in a.index])
    print(er.to_string(index=False))
    er.to_csv(ROOT / "ideaA_ensembles.csv", index=False)
    eb = [pair(f, ens(f, tags_of(df, best)), ens(f, tags_of(df, "cls|lgbm")), f"ens best A {best} - ens cls lgbm")]
    for e in ENCS:
        eb.append(pair(f, ens(f, tags_of(df, best)), ens(f, tags_of(df, f"cls|{e}")), f"ens best A - ens cls {e}"))
    eb = pd.DataFrame(eb)
    print(eb.to_string(index=False))
    eb.to_csv(ROOT / "ideaA_ens_paired.csv", index=False)
    (ROOT / "ideaA_choice.json").write_text(json.dumps(
        {"best_ideaA": best, "best_neural_cls_inner": a.loc[[f"cls|{e}" for e in ENCS], "inner_mcc"].idxmax()}))


def baseline():
    f = "Fval"
    df = runs(f)
    t = tags_of(df, "cls|lgbm")
    p = ens(f, t)
    lab = C.labels()
    assert set(p.sample_id) == set(lab.loc[lab.split == "val", "sample_id"])
    keep = ["sample_id"] + metrics.PROB_COLS + ["pred_excess"]
    p[keep].to_parquet(ROOT / "BASELINE_lgbm_ens_val.parquet", index=False)
    res = metrics.evaluate(p, lab, "val", 1000)
    (ROOT / "BASELINE_metrics_val.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(t, {k: res["all"][k] for k in ("mcc", "macro_f1", "accuracy", "ic_mean_daily")}, res["all"]["n"])


def ideaB():
    ch = json.loads((ROOT / "ideaA_choice.json").read_text())
    bestA, bestN = ch["best_ideaA"], ch["best_neural_cls_inner"]
    models = ["cls|lgbm", "cls|lgbm|no_macro", "cls|groups_only", "cls|gru", "cls|itransformer", bestA,
              f"{bestN}|no_macro"]
    allagg, allens, allpr = [], [], []
    for f in K.FOLDS:
        df = runs(f)
        df = df[df.model.isin(models)]
        a = agg(df).reindex([m for m in models if m in set(df.model)])
        a.insert(0, "fold", f)
        er = pd.DataFrame([ens_row(f, df, m) for m in a.index]).set_index("model")
        base = ens(f, tags_of(df, "cls|lgbm"))
        prs = []
        for m in a.index:
            pm = ens(f, tags_of(df, m))
            if m != "cls|lgbm":
                prs.append({**pair(f, pm, base, f"{m} - cls|lgbm (ens)"), "model": m})
        for m, b in (("cls|lgbm|no_macro", "cls|lgbm"), (f"{bestN}|no_macro", bestN)):
            if m in a.index:
                prs.append({**pair(f, ens(f, tags_of(df, m)), ens(f, tags_of(df, b)), f"{m} - {b} (ens)"),
                            "model": m + " vs plain"})
        # per-seed paired vs lgbm same seed
        for m in a.index:
            if m == "cls|lgbm":
                continue
            for s in SEEDS:
                tm = [t for t in tags_of(df, m) if t.endswith(f"_s{s}")]
                if tm:
                    allpr.append({**pair(f, P(f, tm[0]), P(f, f"cls_lgbm_s{s}"), f"{m} - cls|lgbm"), "seed": s})
        print(f"===== {f}")
        print(a.drop(columns=["fold"]).to_string())
        print(er.to_string())
        prs = pd.DataFrame(prs)
        print(prs.to_string(index=False))
        allagg.append(a)
        allens.append(er.assign(fold=f))
        allens[-1] = allens[-1].join(prs.set_index("model")[["d_mcc", "mcc_lo", "mcc_hi", "mcc_x0", "d_f1", "f1_x0",
                                                              "d_ic", "ic_lo", "ic_hi", "ic_x0"]], how="left")
        prs.to_csv(ROOT / f"ideaB_{f}_ens_paired.csv", index=False)
    A = pd.concat(allagg)
    A.to_csv(ROOT / "ideaB_aggregate.csv")
    E = pd.concat(allens)
    E.to_csv(ROOT / "ideaB_ensembles.csv")
    S = pd.DataFrame(allpr)
    S.to_csv(ROOT / "ideaB_seed_paired.csv", index=False)
    sc = S.groupby(["comparison", "fold"], sort=False).agg(d_mcc=("d_mcc", "mean"),
                                                         pos=("mcc_x0", lambda x: (x == "+").sum()),
                                                         neg=("mcc_x0", lambda x: (x == "-").sum())).round(4)
    print(sc.unstack("fold").to_string())
    # cross-fold verdict on ensembles vs lgbm ensemble (CI on MCC)
    rows = []
    for m in models:
        e = E.reset_index()
        e = e[e.model == m]
        r = {"model": m, "folds": len(e), "mean_ens_mcc": round(e.ens_mcc.mean(), 4),
             "mean_seed_mcc": round(A[A.index == m]["mcc_mean"].mean(), 4),
             "mean_ens_ic": round(e.ens_ic.mean(), 4)}
        if m != "cls|lgbm":
            r.update(win=(e.mcc_x0 == "+").sum(), tie=(e.mcc_x0 == "").sum(), loss=(e.mcc_x0 == "-").sum(),
                     mean_d_mcc=round(e.d_mcc.mean(), 4),
                     ic_win=(e.ic_x0 == "+").sum(), ic_loss=(e.ic_x0 == "-").sum())
        for f in K.FOLDS:
            x = e[e.fold == f]
            r[f"ens_mcc_{f}"] = x.ens_mcc.iloc[0] if len(x) else np.nan
        rows.append(r)
    V = pd.DataFrame(rows)
    print(V.to_string(index=False))
    V.to_csv(ROOT / "ideaB_crossfold.csv", index=False)


if __name__ == "__main__":
    {"ideaA": ideaA, "baseline": baseline, "ideaB": ideaB}[sys.argv[1]]()
