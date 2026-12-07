"""Bước 1 head 1: so A (mốc) với B/C/D/E (đặc trưng mặt cắt ngang, nhãn hạng) bằng cùng một LightGBM, 3 fold × 5 seed.
Luật quyết định và định nghĩa biến thể: NHAT_KY_LAPTOP.md §10 (chốt trước khi chạy).

Nạp bảng / token / fold bằng laptop_head1/bakeoff.py (test không bao giờ được đọc; fold đã kiểm trùng select_rows).
LightGBM y như Training_model_team/exp_text_v2/lgbm_text.run_fold (tham số, cân bằng lớp, dừng sớm trên inner, 5 seed).

python run_xs.py --variants A_ob B_ob C_ob D_ob E_ob A_no B_no
  ->  results/laptop/head1_xs/{summary.csv, paired.csv, preds/<variant>_<fold>.parquet}
"""
import argparse
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK = HERE.parent
os.environ.setdefault("FINSTAR_PARQUET", str(TASK.parent / "ready_to_train_v4_4.parquet"))
sys.path[:0] = [str(HERE), str(TASK / "laptop_head1")]

import lightgbm as lgb  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402

import bakeoff as B  # noqa: E402
import ev_features as EV  # noqa: E402
import xs_features as XS  # noqa: E402

B.SHA["table"] = "d1d3f1b74ca66dd8dea50e0b939a5b2372b6b3928a8a163b409aafa727341167"  # ready_to_train_v4_4
OUT = TASK / "results/laptop/head1_xs"
SEEDS = range(5)
PARAMS = dict(objective="multiclass", num_class=3, num_leaves=31, learning_rate=0.03, min_data_in_leaf=200,
              feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1, lambda_l2=1.0, verbose=-1,
              num_threads=int(os.environ.get("LGB_THREADS", 8)))
REF = {"A_ob": (0.579, 0.523, 0.500), "A_no": (0.581, 0.515, 0.497)}  # PC1 compare.md
VARIANTS = {  # tên -> (sổ lệnh, nhóm đặc trưng, nhãn)
    "A_ob": ("ob_lag1", "base", "cls"), "B_ob": ("ob_lag1", "base+xs", "cls"), "C_ob": ("ob_lag1", "xs_only", "cls"),
    "D_ob": ("ob_lag1", "base+xs-macro", "cls"), "E_ob": ("ob_lag1", "base+xs", "rank"),
    "A_no": ("no_ob", "base", "cls"), "B_no": ("no_ob", "base+xs", "cls"),
    "F_ob": ("ob_lag1", "base+ev", "cls"), "F_no": ("no_ob", "base+ev", "cls")}  # §11
CACHE = {}


def load_all(ob):
    """-> meta (bakeoff), X nền (tab + token, NaN = thiếu, + ticker/sector), raw (ticker, date, raw_*), sector, cột nguồn xs."""
    if ob in CACHE:
        return CACHE[ob]
    if "meta" not in CACHE:
        CACHE["meta"], CACHE["base"] = B.load_table()
        raw = pd.read_parquet(B.PARQUET, columns=["sample_id", "ticker", "date", "raw_close", "raw_ref_price",
                                                  "raw_matched_value"], filters=B.NO_TEST)
        assert raw["sample_id"].tolist() == CACHE["meta"]["sample_id"].tolist()
        raw["date"] = pd.to_datetime(raw["date"])
        CACHE["raw"] = raw.drop(columns="sample_id")
    meta, base, raw = CACHE["meta"], CACHE["base"], CACHE["raw"]
    tok, cols = B.load_tokens(meta, ob)
    tok_path = B.tokens_path(ob)[0]
    ids = pd.read_parquet(tok_path, columns=["sample_id", "ticker_id", "sector_id"], filters=B.NO_TEST)
    assert ids["sample_id"].tolist() == meta["sample_id"].tolist()
    X = {}
    for j in range(base["tab"].shape[1]):
        X[f"tab_{j}"] = np.where(base["tab_mask"][:, j] > 0, base["tab"][:, j], np.nan)
    for g in B.TOKEN_GROUPS:
        for j, c in enumerate(cols[g]):
            X[f"{g}.{c}"] = np.where(tok[f"{g}_mask"][:, j] > 0, tok[g][:, j], np.nan)
    X = pd.DataFrame(X)
    X["ticker"], X["sector"] = pd.Categorical(ids["ticker_id"]), pd.Categorical(ids["sector_id"])
    src = [f"{g}.{c}" for g in ("tech", "trade") for c in cols[g]]
    CACHE[ob] = (meta, X, raw, ids["sector_id"].to_numpy(), src)
    return CACHE[ob]


def build(name):
    ob, feats, _ = VARIANTS[name]
    meta, X, raw, sector, src = load_all(ob)
    if feats == "base":
        F = X
    elif feats == "base+ev":
        if "ev" not in CACHE:
            CACHE["ev"] = EV.ev_block(raw, EV.load_events())
        F = pd.concat([X, CACHE["ev"]], axis=1)
    else:
        key = f"xs_{ob}"
        if key not in CACHE:
            CACHE[key] = XS.xs_block(X, raw, sector, src)
        F = pd.concat([X, CACHE[key]], axis=1)
        if feats == "xs_only":
            F = F.drop(columns=src)
        elif feats == "base+xs-macro":
            F = F.drop(columns=[c for c in F if c.startswith("macro.")])
    XS.assert_allowed(F.columns)
    return meta, F


def rank_target(meta):
    """Hạng Gauss trong ngày của excess_return_5d, trên các dòng head1_mask = 1."""
    ok = meta["head1_mask"] == 1
    e = meta["excess_return_5d"].where(ok)
    g = e.groupby(meta["date"])
    day_rank = g.rank()
    day_count = g.transform("count")
    q = (day_rank - 0.5) / day_count
    return pd.Series(norm.ppf(q), index=meta.index)


def fit_cls(F, y, fit, inner, ev):
    cnt = np.bincount(y[fit], minlength=3)
    w = len(fit) / (3 * cnt)
    P, iters = 0, []
    for s in SEEDS:
        d_fit = lgb.Dataset(F.iloc[fit], y[fit], weight=w[y[fit]], categorical_feature=["ticker", "sector"])
        d_in = lgb.Dataset(F.iloc[inner], y[inner], weight=w[y[inner]], reference=d_fit)
        b = lgb.train(PARAMS | {"seed": s}, d_fit, 3000, valid_sets=[d_in], callbacks=[lgb.early_stopping(100, verbose=False)])
        seed_pred = b.predict(F.iloc[ev], num_iteration=b.best_iteration)
        P = P + seed_pred / len(SEEDS)
        iters.append(b.best_iteration)
    return P, P[:, 2] - P[:, 1], iters


def fit_rank(F, y, t, fit, inner, ev):
    prm = {k: v for k, v in PARAMS.items() if k not in ("objective", "num_class")} | {"objective": "regression"}
    s_in, s_ev, iters = 0, 0, []
    for s in SEEDS:
        d_fit = lgb.Dataset(F.iloc[fit], t[fit], categorical_feature=["ticker", "sector"])
        d_in = lgb.Dataset(F.iloc[inner], t[inner], reference=d_fit)
        b = lgb.train(prm | {"seed": s}, d_fit, 3000, valid_sets=[d_in], callbacks=[lgb.early_stopping(100, verbose=False)])
        pred_in = b.predict(F.iloc[inner], num_iteration=b.best_iteration)
        s_in = s_in + pred_in / len(SEEDS)
        pred_ev = b.predict(F.iloc[ev], num_iteration=b.best_iteration)
        s_ev = s_ev + pred_ev / len(SEEDS)
        iters.append(b.best_iteration)
    z = lambda v: np.c_[v, v ** 2]  # noqa: E731
    cal = LogisticRegression(max_iter=1000, class_weight="balanced").fit(z(s_in), y[inner])  # chỉ inner
    return cal.predict_proba(z(s_ev)), s_ev, iters


def auc_s(y_lab, s):
    m = y_lab != -1
    return float(roc_auc_score(y_lab[m] == 1, s[m]))


def paired_boot(y_lab, dates, s_x, s_a, n=1000, seed=0):
    """Chênh AUC UP/DOWN (x − a) trên cùng dòng chấm, bootstrap khối 5 phiên."""
    m = y_lab != -1
    y, d, sx, sa = y_lab[m] == 1, dates[m], s_x[m], s_a[m]
    days = np.sort(np.unique(d))
    blk = np.searchsorted(days, d) // 5
    idx = []
    for b in range(blk.max() + 1):
        idx.append(np.flatnonzero(blk == b))
    rng, vals = np.random.default_rng(seed), []
    for _ in range(n):
        ii = np.concatenate([idx[b] for b in rng.integers(0, len(idx), len(idx))])
        auc_x = roc_auc_score(y[ii], sx[ii])
        auc_a = roc_auc_score(y[ii], sa[ii])
        vals.append(auc_x - auc_a)
    return float(np.quantile(vals, 0.025)), float(np.quantile(vals, 0.975))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", nargs="+", default=list(VARIANTS))
    ap.add_argument("--folds", nargs="+", default=B.FOLDS)
    a = ap.parse_args()
    (OUT / "preds").mkdir(parents=True, exist_ok=True)
    for name in a.variants:
        meta, F = build(name)
        y_lab = meta["label_direction"].to_numpy()
        y = np.searchsorted(B.CLASSES, y_lab)
        dates, exc = meta["date"].to_numpy(), meta["excess_return_5d"].to_numpy()
        t = rank_target(meta).to_numpy() if VARIANTS[name][2] == "rank" else None
        print(f"== {name} {F.shape}", flush=True)
        for fold in a.folds:
            idx = B.fold_split(meta, fold)
            if fold == "Fval":
                assert tuple(map(len, idx)) == B.FOLD_CHECK["Fval"], tuple(map(len, idx))
            fit, inner, ev = idx
            t0 = time.time()
            if t is None:
                P, s, iters = fit_cls(F, y, fit, inner, ev)
            else:
                P, s, iters = fit_rank(F, y, t, fit, inner, ev)
            B.write_preds(meta, ev, P, s, OUT / "preds" / f"{name}_{fold}.parquet")
            r = B.score(y_lab[ev], P, s, dates[ev], exc[ev])
            r["AUC_UPDOWN"] = auc_s(y_lab[ev], s)  # = p_up − p_down cho cls; điểm s cho rank
            rounded = {}
            for k, v in r.items():
                rounded[k] = round(v, 5)
            pred_flat = round(float((P.argmax(1) == 0).mean()), 3)
            runtime_s = time.time() - t0
            row = {"variant": name, "fold": fold, "n_feat": F.shape[1], **rounded,
                   "pred_flat": pred_flat, "iters": "/".join(map(str, iters)),
                   "n_eval": len(ev), "runtime_s": round(runtime_s, 1)}
            pd.DataFrame([row]).to_csv(OUT / "summary.csv", mode="a", header=not (OUT / "summary.csv").exists(), index=False)
            print(row, flush=True)
            base = "A_" + name.split("_")[1]
            pa = OUT / "preds" / f"{base}_{fold}.parquet"
            if name != base and pa.exists():
                A = pd.read_parquet(pa)
                ev_ids = meta["sample_id"].to_numpy()[ev]
                assert A["sample_id"].tolist() == ev_ids.tolist()
                sa = A["pred_excess"].to_numpy()
                lo, hi = paired_boot(y_lab[ev], dates[ev], s, sa)
                auc_base = auc_s(y_lab[ev], sa)
                prow = {"variant": name, "vs": base, "fold": fold, "d_auc": round(r["AUC_UPDOWN"] - auc_base, 5),
                        "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)}
                pd.DataFrame([prow]).to_csv(OUT / "paired.csv", mode="a", header=not (OUT / "paired.csv").exists(), index=False)
                print(prow, flush=True)


if __name__ == "__main__":
    main()
