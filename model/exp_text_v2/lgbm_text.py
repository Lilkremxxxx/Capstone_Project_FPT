"""Thêm chữ (dữ kiện fact sheet, KHÔNG gồm tin tức) vào LightGBM có làm dự báo chiều tốt hơn không? Data v2, train + val.

Chia giống baseline nhóm (data.select_rows): fit / inner (10% ngày cuối, purge 5) / chấm; 3 fold: 2023, 2024, val.
Tham số LightGBM theo BASELINE_README (num_leaves 31, lr 0.03, min_data_in_leaf 200, bagging 0.8, dừng sớm trên inner),
5 seed, ensemble = trung bình xác suất. Chấm + so cặp bằng metrics.py của gói (bootstrap khối 5 phiên).

Biến thể (cùng phần số NUM = 106 cột của baseline nhóm + mã/ngành):
  num       chỉ số
  sign      + L1: số dữ kiện +/− và tổng độ quan trọng theo 6 nhóm (bctc, esg, market, memory, ohlcv, sector)
  value     + L2: con số của từng loại dữ kiện (metric -> value)
  emb       + L3: trung bình embedding bge-m3 của câu theo nhóm, PCA 8 chiều / nhóm (fit trên fit)
  text      + L1 + L2 + L3

python exp_text_v2/lgbm_text.py --variants num sign value      ->  exp_text_v2/preds/*.parquet, exp_text_v2/result.md
"""
import argparse
import importlib.util
import json
import os
import sys

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]
from finstar_train import data  # noqa: E402
from embed_facts import facts  # noqa: E402

spec = importlib.util.spec_from_file_location("pkg_metrics", os.path.join(os.path.dirname(data.DATA_DIR), "metrics.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

GROUPS = ("tech", "trade", "esg", "media", "bctc", "macro", "cal")
MODS = ("bctc", "esg", "market", "memory", "ohlcv", "sector")  # mọi nhóm dữ kiện trừ tin tức
FOLDS = {"F2023": 2023, "F2024": 2024, "Fval": None}
SEEDS = range(5)
PARAMS = dict(objective="multiclass", num_class=3, num_leaves=31, learning_rate=0.03, min_data_in_leaf=200,
              feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1, lambda_l2=1.0, num_threads=16, verbose=-1)
PRED_DIR = os.path.join(HERE, "preds")


def num_features(df):
    tab, m = data.array(df, "tabular_safe_vector"), data.array(df, "tabular_safe_mask")
    X = {}
    for j in range(tab.shape[1]):
        X[f"tab_{j}"] = np.where(m[:, j] > 0, tab[:, j], np.nan)
    t = data.tokens(df, GROUPS)
    spec_path = data.TOKENS.replace("token_features.parquet", "token_spec.json")
    token_spec = json.load(open(spec_path, encoding="utf-8"))
    cols = token_spec["groups"]
    for g in GROUPS:
        for j, c in enumerate(cols[g]["columns"]):
            X[f"{g}.{c}"] = np.where(t[f"{g}_mask"][:, j] > 0, t[g][:, j], np.nan)
    X = pd.DataFrame(X, index=df["sample_id"])
    X["ticker"], X["sector"] = pd.Categorical(t["ids"][:, 0]), pd.Categorical(t["ids"][:, 1])
    return X


def sign_features(F, ids):
    f = F[F["mod"].isin(MODS)].assign(pos=lambda d: d["dir"].eq("+"), neg=lambda d: d["dir"].eq("-"),
                                      sal=lambda d: pd.to_numeric(d["sal"], errors="coerce").fillna(0))
    f = f.assign(sal_pos=f["sal"] * f["pos"], sal_neg=f["sal"] * f["neg"])
    sums = f.groupby(["sample_id", "mod"])[["pos", "neg", "sal_pos", "sal_neg"]].sum()
    g = sums.unstack("mod")
    g.columns = [f"s.{m}.{k}" for k, m in g.columns]
    return g.reindex(ids).fillna(0.0).astype(float)  # không có dữ kiện của nhóm = 0 dữ kiện


def value_features(F, ids, min_cov=0.002):
    f = F[F["mod"].isin(MODS)].assign(value=lambda d: pd.to_numeric(d["value"], errors="coerce")).dropna(subset=["value"])
    v = f.pivot_table(index="sample_id", columns="metric", values="value", aggfunc="mean")
    n_present = v.notna().sum()
    v = v.loc[:, n_present >= min_cov * len(ids)]
    v.columns = [f"v.{c}" for c in v.columns]
    return v.reindex(ids)  # không nêu = NaN


def emb_means(F, ids):
    z = np.load(os.path.join(HERE, "phrase_emb.npz"), allow_pickle=True)
    row = {p: i for i, p in enumerate(z["phrases"])}
    in_mods = F["mod"].isin(MODS)
    has_emb = F["phrase"].isin(row)
    f = F[in_mods & has_emb]
    out = {}
    for m in MODS:
        s = f[f["mod"] == m]
        E = pd.DataFrame(z["emb"][s["phrase"].map(row).to_numpy()], index=s["sample_id"].to_numpy())
        out[m] = E.groupby(level=0).mean().reindex(ids)  # [N, 1024], NaN khi không có dữ kiện nhóm này
    return out


def emb_features(means, fit_ids, ids, k=8):
    cols = {}
    for m, E in means.items():
        pca = PCA(k, random_state=0).fit(E.loc[fit_ids].dropna().to_numpy())  # chỉ fit trên phần fit
        has = E.notna().all(axis=1).to_numpy()
        Z = np.full((len(ids), k), np.nan)
        E_rows = E.to_numpy()[has]
        Z[has] = pca.transform(E_rows)
        cols.update({f"e.{m}.{j}": Z[:, j] for j in range(k)})
    return pd.DataFrame(cols, index=ids)


def run_fold(X, y, parts):
    fit, inner, ev = parts
    cnt = np.bincount(y.loc[fit], minlength=3)
    w = len(fit) / (3 * cnt)  # cân bằng lớp theo tần suất trên fit, áp cho cả fit và inner
    P, iters = 0, []
    for s in SEEDS:
        d_fit = lgb.Dataset(X.loc[fit], y.loc[fit], weight=w[y.loc[fit]], categorical_feature=["ticker", "sector"])
        d_in = lgb.Dataset(X.loc[inner], y.loc[inner], weight=w[y.loc[inner]], reference=d_fit)
        b = lgb.train(PARAMS | {"seed": s}, d_fit, 3000, valid_sets=[d_in], callbacks=[lgb.early_stopping(100, verbose=False)])
        seed_pred = b.predict(X.loc[ev], num_iteration=b.best_iteration)
        P = P + seed_pred / len(SEEDS)
        iters.append(b.best_iteration)
    return pd.DataFrame({"sample_id": ev, "p_flat": P[:, 0], "p_down": P[:, 1], "p_up": P[:, 2],
                         "pred_excess": P[:, 2] - P[:, 1]}), iters


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", nargs="+", default=["num", "sign", "value", "emb", "text"])
    a = ap.parse_args()
    assert a.variants[0] == "num", "num phải chạy đầu để làm mốc so cặp"
    data.verify_parquet()
    df = data.load(["tabular_safe_vector", "tabular_safe_mask"], splits=("train", "val"))
    ids = df["sample_id"]
    y = pd.Series(df["y"].to_numpy(), index=ids)
    F = facts()
    assert set(F["sample_id"]) <= set(ids)
    blocks = {"num": num_features(df), "sign": sign_features(F, ids), "value": value_features(F, ids)}
    print({k: v.shape for k, v in blocks.items()}, flush=True)
    if {"emb", "text"} & set(a.variants):
        means = emb_means(F, ids)
    else:
        means = None
    labels = M.load_labels(data.PARQUET)
    os.makedirs(PRED_DIR, exist_ok=True)
    rows = []
    for fold, year in FOLDS.items():
        parts = []
        for p in ("fit", "inner", "val"):
            part_rows = data.select_rows(p, fold=year)
            parts.append(part_rows["sample_id"].to_numpy())
        lab = labels.assign(split=np.where(labels["sample_id"].isin(parts[2]), "eval", "other"))
        lab.loc[lab["sample_id"].isin(parts[0]), "split"] = "train"  # lớp đa số tính trên fit
        base = None
        for v in a.variants:
            use = {"num": ["num"], "sign": ["num", "sign"], "value": ["num", "value"], "emb": ["num", "emb"],
                   "text": ["num", "sign", "value", "emb"]}[v]
            Xs = [blocks[b] for b in use if b != "emb"]
            if "emb" in use:
                Xs.append(emb_features(means, parts[0], ids))
            X = pd.concat(Xs, axis=1)
            preds, iters = run_fold(X, y, parts)
            preds.to_parquet(os.path.join(PRED_DIR, f"{v}_{fold}.parquet"), index=False)
            if v == "num":
                base = preds
            r = M.evaluate(preds, lab, split="eval", baseline=None if v == "num" else base)
            al, ct, kt = r["all"], r["co_tin"], r["khong_tin"]
            d = al.get("minus_baseline")
            rows.append({"fold": fold, "variant": v, "n_feat": X.shape[1], "iters": iters, "mcc": M._fmt(al["mcc"]),
                         "d_mcc": M._fmt(d["mcc"]) if d else "", "f1": al["macro_f1"]["value"],
                         "ic": al["ic_mean_daily"]["value"], "d_ic": M._fmt(d["ic_mean_daily"]) if d else "",
                         "mcc_co_tin": ct["mcc"]["value"], "mcc_khong_tin": kt["mcc"]["value"],
                         "d_mcc_co_tin": M._fmt(ct["minus_baseline"]["mcc"]) if d else ""})
            print(json.dumps(rows[-1], ensure_ascii=False), flush=True)
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(HERE, f"result_{'_'.join(a.variants)}.csv"), index=False)
    print(R.drop(columns=["iters"]).to_string(index=False))


if __name__ == "__main__":
    main()
