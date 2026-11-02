"""B2: baseline head 1 trên 3 fold thời gian (2023, 2024, val 2025H1), báo cáo tách MCC (FLAT / chiều) và CI khối 5 ngày.

- bvol:     range_20 < ngưỡng (chọn trên train của fold) -> FLAT, còn lại -> UP. Mô hình "chỉ biến động".
- bmom:     như bvol nhưng phần không FLAT theo dấu ret_5 / ret_20 (động lượng hoặc đảo chiều, chọn trên train).
- t0b:      LightGBM 43 đặc trưng như t0_baseline.py (để so cùng giao thức fold).
- t0b_fair: t0b bỏ giá trị mức (giá, khối lượng, macro mức) + mã cổ phiếu dạng categorical (parquet không có cột ngành).
- t0b_fair_emb (B3, CH2): t0b_fair + embedding tin tức PCA 32 + has_news (runs/t0/news_emb_pca32.parquet, t0_news_emb.py).
- fair+<nhóm> (F1): t0b_fair + một nhóm của token_features_v1 (gói FinSTAR_train_data_v1) kèm mask; bảng Δ so cặp với t0b_fair.

Fold: train = split train trước năm đánh giá; đánh giá từ 09/01 (≥ 5 phiên sau ngày train cuối, tránh nhãn chồng).
LightGBM dừng sớm trên chính fold đánh giá, giống T0b gốc và giống cách T1 chọn checkpoint trên val (lạc quan như nhau).
Test không được chấm ở đây; preds fold val (+ test, chỉ ghi) -> runs/preds_{bvol,bmom,t0b_fair}.parquet.

python t0_folds.py                                  ->  runs/t0/report_folds.md, runs/t0/folds.csv
python t0_folds.py --models t0b_fair t0b_fair_emb --tag text_emb  ->  runs/t0/report_text_emb.md
python t0_folds.py --models t0b_fair fair+all fair+tech_long ... --tag tokens   ->  runs/t0/report_tokens.md
"""
import argparse
import json
import os

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.utils.class_weight import compute_sample_weight

from finstar_train import data, features, metrics
from t0_token_scan import TOK, load_tokens

SEED = 0
LEVEL = ["tab_0", "tab_2", "macro_0", "macro_3", "macro_5", "macro_7"]  # giá, khối lượng, Brent, DXY, US10Y, USDVND: trôi theo thời gian
FOLDS = {"2023": ("2023-01-01", "2023-01-09", "2024-01-01"), "2024": ("2024-01-01", "2024-01-09", "2025-01-01")}
LGB = dict(n_estimators=2000, learning_rate=0.02, num_leaves=31, min_child_samples=200, subsample=0.8, subsample_freq=1,
           colsample_bytree=0.8, reg_lambda=1.0, random_state=SEED, verbose=-1, n_jobs=4)


def token_sets(T):
    """Nhóm token theo nguồn thông tin (không theo file): cột giá trị + mask không hằng. Bỏ macro_tabular_* (đã có trong X)."""
    g = {k: v["columns"] for k, v in json.load(open(os.path.join(TOK, "token_spec.json"), encoding="utf-8"))["groups"].items()}
    S = {"tech_long": ["dist_hi252", "dist_lo252", "mom_120_20", "beta60", "rs20", "size", "ma20_50", "bbw"],
         "tech_ob": ["obi5", "szr5", "hit_up5", "hit_dn5"],
         "foreign": ["fnet5", "fown", "fown_chg20", "m_foreign", "foreign_net_share", "foreign_gross_share"],
         "trade_px": ["close_vs_ref", "range_vs_ref", "body_vs_ref", "log_matched_value"],
         "macro_new": [c for c in g["macro"] if not c.startswith("macro_tabular")],
         "media": g["media"], "bctc": g["bctc"], "esg": g["esg"], "cal": g["cal"] + ["cal_dow", "cal_month"]}
    S["all"] = list(dict.fromkeys(sum(S.values(), []) + g["tech"] + g["trade"] + ["sector_id"]))
    return {k: v + [m for c in v if (m := f"mk_{c}") in T and T[m].nunique() > 1] for k, v in S.items()}


def rule(X, y, tr, use_dir):
    """Chọn (phân vị ngưỡng range_20, luật chiều) theo MCC trên train. Trả hàm mask -> (P, pred_excess) và ghi chú."""
    v = X["range_20"].to_numpy()
    dirs = [None] if not use_dir else [(k, s) for k in ("ret_5", "ret_20") for s in (1, -1)]  # s = 1 động lượng, −1 đảo chiều

    def make(th, d):
        def pred(m):
            up = np.ones(m.sum(), bool) if d is None else d[1] * X[d[0]].to_numpy()[m] > 0
            cls = np.where(v[m] < th, 0, np.where(up, 2, 1))
            P = np.full((len(cls), 3), 0.01)
            P[np.arange(len(cls)), cls] = 0.98
            return P, (np.zeros(len(cls)) if d is None else d[1] * X[d[0]].to_numpy()[m])
        return pred

    best = max(((metrics.mcc(metrics._cm(y[tr], make(np.quantile(v[tr], q), d)(tr)[0].argmax(1))), q, d)
                for q in np.arange(0.3, 0.75, 0.05) for d in dirs), key=lambda t: t[0])
    _, q, d = best
    return make(np.quantile(v[tr], q), d), f"q={q:.2f} " + ("UP" if d is None else f"{d[0]} {'động lượng' if d[1] > 0 else 'đảo chiều'}")


def gbm(X, y, ex, tr, ev):
    w = compute_sample_weight("balanced", y[tr])
    clf = lgb.LGBMClassifier(objective="multiclass", **LGB)
    clf.fit(X[tr], y[tr], sample_weight=w, eval_set=[(X[ev], y[ev])],
            eval_sample_weight=[compute_sample_weight("balanced", y[ev])], callbacks=[lgb.early_stopping(100, verbose=False)])
    reg = lgb.LGBMRegressor(objective="huber", alpha=4.6, **LGB)
    reg.fit(X[tr], ex[tr], eval_set=[(X[ev], ex[ev])], eval_metric="l1", callbacks=[lgb.early_stopping(100, verbose=False)])
    return (lambda m: (clf.predict_proba(X[m]), reg.predict(X[m]))), f"iter {clf.best_iteration_}/{reg.best_iteration_}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["bvol", "bmom", "t0b", "t0b_fair"])
    ap.add_argument("--tag", default="folds")
    a = ap.parse_args()
    data.verify_parquet()
    df = data.load(["ohlcv_window", "tabular_feature_vector", "tabular_mask_vector", "macro_tabular"])
    X = features.numeric_features(df)
    X_fair = X.drop(columns=LEVEL).assign(ticker=df["ticker"].astype("category"))
    if "t0b_fair_emb" in a.models:
        E = pd.read_parquet(os.path.join(data.RUNS, "t0", "news_emb_pca32.parquet")).set_index("sample_id").loc[df["sample_id"]]
        X_emb = pd.concat([X_fair, E.reset_index(drop=True)], axis=1)
    Xs = {"t0b": X, "t0b_fair": X_fair}
    if "t0b_fair_emb" in a.models:
        Xs["t0b_fair_emb"] = X_emb
    if any(m.startswith("fair+") for m in a.models):
        T = load_tokens(df["sample_id"])
        for k, cols in token_sets(T).items():
            Xs[f"fair+{k}"] = pd.concat([X_fair, T[cols]], axis=1)
            assert Xs[f"fair+{k}"].columns.is_unique, k
    y, ex, date = df["y"].to_numpy(), df["excess_return_5d"].to_numpy(), pd.to_datetime(df["date"])
    df["range_20"] = X["range_20"].to_numpy()
    is_tr = (df["split"] == "train").to_numpy()
    folds = {k: (is_tr & (date < a).to_numpy(), is_tr & ((date >= b) & (date < c)).to_numpy()) for k, (a, b, c) in FOLDS.items()}
    folds["val"] = (is_tr, (df["split"] == "val").to_numpy())
    vt = df["split"].isin(["val", "test"]).to_numpy()

    rows, base = [], {}
    for fold, (tr, ev) in folds.items():
        for name in a.models:
            if name in ("bvol", "bmom"):
                pred, note = rule(X, y, tr, name == "bmom")
            else:
                pred, note = gbm(Xs[name], y, ex, tr, ev)
            P, R = pred(ev)
            preds = pd.DataFrame({"sample_id": df.loc[ev, "sample_id"].to_numpy(), "split": "x", "p_flat": P[:, 0],
                                  "p_down": P[:, 1], "p_up": P[:, 2], "pred_excess": R, "explanation": None})
            d = metrics.frame(preds, df[ev])
            d["range_20"] = d["sample_id"].map(df.set_index("sample_id")["range_20"])
            pt, ci = metrics.point(d), metrics.bootstrap(d, n=500)
            rho = d["p_flat"].corr(-d["range_20"], method="spearman") if d["p_flat"].nunique() > 1 else np.nan
            rows.append(dict(fold=fold, model=name, n=pt["n"], mcc=pt["mcc"], mcc_lo=ci["mcc"][0], mcc_hi=ci["mcc"][1],
                             auc_flat=pt["auc_flat"], auc_dir=pt["auc_dir"], auc_dir_lo=ci["auc_dir"][0],
                             auc_dir_hi=ci["auc_dir"][1], mcc_dir=pt["mcc_dir"], rank_ic=pt["rank_ic"],
                             rank_ic_t=pt["rank_ic_t"], rho_vol=rho, note=note))
            if name == "t0b_fair":
                base[fold] = (d, pt)
            elif name.startswith("fair+") and fold in base:  # bootstrap cặp với t0b_fair trên cùng các ngày
                bd, bpt = base[fold]
                dci = metrics.bootstrap(d, other=bd, n=500)
                rows[-1].update(d_mcc=pt["mcc"] - bpt["mcc"], d_mcc_lo=dci["mcc"][0], d_mcc_hi=dci["mcc"][1],
                                d_auc_dir=pt["auc_dir"] - bpt["auc_dir"], d_auc_lo=dci["auc_dir"][0], d_auc_hi=dci["auc_dir"][1],
                                d_ic=pt["rank_ic"] - bpt["rank_ic"], d_ic_lo=dci["rank_ic"][0], d_ic_hi=dci["rank_ic"][1])
            print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in rows[-1].items()}, flush=True)
            if fold == "val" and name != "t0b" and a.tag == "folds":  # t0b gốc giữ preds_t0b.parquet của t0_baseline.py
                P, R = pred(vt)
                data.save_preds(df[vt], P, R, name)
    R_ = pd.DataFrame(rows)
    R_.to_csv(os.path.join(data.RUNS, "t0", f"{a.tag}.csv"), index=False)
    write_md(R_, a.tag)


def write_md(R, tag="folds"):
    def f(v, lo=None, hi=None):
        return "—" if v != v else (f"{v:+.3f}" if lo is None else f"{v:+.3f} [{lo:+.3f}, {hi:+.3f}]")
    lines = ["# Baseline trên 3 fold thời gian (B2)", "",
             "Fold 2023/2024: train = split train trước năm đó, đánh giá từ 09/01. Fold val: train = toàn bộ train, đánh giá val 2025H1.",
             "CI 95%: bootstrap 500 lần theo khối 5 ngày. AUC chiều = UP vs DOWN trên mẫu không FLAT (theo p_up − p_down).",
             "ρ = Spearman(p_flat, −range_20). LightGBM dừng sớm trên fold đánh giá (lạc quan, giống T0b gốc).", "",
             "| Fold | Model | MCC [CI] | AUC FLAT | AUC chiều [CI] | MCC chiều | Rank-IC (t) | ρ | Ghi chú |", "|---" * 9 + "|"]
    for r in R.itertuples():
        lines.append(f"| {r.fold} | {r.model} | {f(r.mcc, r.mcc_lo, r.mcc_hi)} | {r.auc_flat:.3f} | "
                     f"{f(r.auc_dir, r.auc_dir_lo, r.auc_dir_hi)} | {r.mcc_dir:+.3f} | {f(r.rank_ic)} ({r.rank_ic_t:.2f}) | "
                     f"{f(r.rho_vol)} | {r.note} |")
    m = R.groupby("model", sort=False)[["mcc", "auc_flat", "auc_dir", "mcc_dir", "rank_ic"]].mean()
    lines += ["", "**Trung bình 3 fold**", "", "| Model | MCC | AUC FLAT | AUC chiều | MCC chiều | Rank-IC |", "|---" * 6 + "|"]
    lines += [f"| {k} | {v.mcc:+.3f} | {v.auc_flat:.3f} | {v.auc_dir:.3f} | {v.mcc_dir:+.3f} | {f(v.rank_ic)} |" for k, v in m.iterrows()]
    if "d_mcc" in R:
        lines += ["", "**So cặp với t0b_fair** (bootstrap khối 5 ngày, 500 lần; * = CI không chứa 0)", "",
                  "| Fold | Model | ΔMCC [CI] | ΔAUC chiều [CI] | ΔRank-IC [CI] |", "|---" * 5 + "|"]
        star = lambda lo, hi: " *" if lo > 0 or hi < 0 else ""
        lines += [f"| {r.fold} | {r.model} | {f(r.d_mcc, r.d_mcc_lo, r.d_mcc_hi)}{star(r.d_mcc_lo, r.d_mcc_hi)} | "
                  f"{f(r.d_auc_dir, r.d_auc_lo, r.d_auc_hi)}{star(r.d_auc_lo, r.d_auc_hi)} | {f(r.d_ic, r.d_ic_lo, r.d_ic_hi)}{star(r.d_ic_lo, r.d_ic_hi)} |"
                  for r in R.dropna(subset=["d_mcc"]).itertuples()]
    open(os.path.join(data.RUNS, "t0", f"report_{tag}.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
