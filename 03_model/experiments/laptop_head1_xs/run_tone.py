"""Sắc thái tin thật (tone Gemini) cho head 1 (NHAT_KY_LAPTOP.md §20).

python run_tone.py agree   ->  data/news_tone/tone_gemini.parquet, đồng thuận với gold100_ref.csv (dừng nếu kappa < 0,4)
python run_tone.py uni     ->  kiểm đơn biến chỉ trên train (IC trong ngày, excess TB theo nhóm tone)
python run_tone.py lgb     ->  T_nt vs S_nt, T_ob vs A_ob  ->  results/laptop/head1_xs/{tone.csv, tone_paired.csv}
python run_tone.py mkt     ->  sắc thái chung thị trường (§25): M_nt vs S_nt, M_ob vs A_ob  ->  {mtone.csv, mtone_paired.csv}
"""
import json
import sys

import lightgbm as lgb
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import cohen_kappa_score

import run_xs as R

D = R.TASK / "data/news_tone"
COLS = ["tone.mean5", "tone.min5", "tone.n_neg5", "tone.n_pos5", "tone.today", "tone.strong_neg5"]


def agree():
    rows = [r for f in sorted((D / "out").glob("batch_*.json")) for r in json.loads(f.read_text())]
    g = pd.DataFrame(rows).rename(columns={"sample_id": "article_id"})
    g["article_id"] = g["article_id"].astype(int)
    t = pd.read_csv(D / "titles.csv")
    assert g["article_id"].is_unique and set(g["article_id"]) <= set(t["article_id"])
    print(f"có nhãn {len(g)}/{len(t)} bài; phân bố tone:", g["tone"].value_counts().sort_index().to_dict())
    t.merge(g, on="article_id").to_parquet(D / "tone_gemini.parquet", index=False)
    ref = pd.read_csv(D / "gold100_ref.csv").merge(g, on="article_id")
    print(f"gold100: {len(ref)} bài có nhãn Gemini")
    for c in ("tone_ref", "tone_ref_en"):
        a, b = ref[c].to_numpy(), ref["tone"].to_numpy()
        s3 = np.sign(a) == np.sign(b)
        print(f"  {c}: trùng {np.mean(a == b):.2f} | lệch<=1 {np.mean(abs(a - b) <= 1):.2f} | trùng dấu {s3.mean():.2f} | "
              f"kappa_w {cohen_kappa_score(a, b, weights='quadratic'):.3f} | kappa 3 lớp {cohen_kappa_score(np.sign(a), np.sign(b)):.3f} | "
              f"spearman {spearmanr(a, b).statistic:.2f}")
    print(pd.crosstab(ref["tone_ref"], ref["tone"], rownames=["ref"], colnames=["gemini"]))
    k = cohen_kappa_score(ref["tone_ref"], ref["tone"], weights="quadratic")
    if k < 0.4:
        sys.exit(f"kappa {k:.3f} < 0,4: dừng theo §20, báo người dùng")


def tone_block(meta, raw):
    """Bài có effective_trade_date = phiên i dùng được cho t = i..i+4 (PIT: phiên hiệu lực đã tính giờ đăng)."""
    g = pd.read_parquet(D / "tone_gemini.parquet")
    g["effective_trade_date"] = pd.to_datetime(g["effective_trade_date"])
    cal = np.sort(meta["date"].unique())
    pos = {t: i for i, t in enumerate(cal)}
    g = g[g["effective_trade_date"].isin(set(cal))]
    acc = {}
    for r in g.itertuples():
        i = pos[np.datetime64(r.effective_trade_date)]
        for k in range(5):
            acc.setdefault((r.ticker, i + k), []).append((r.tone, k == 0))
    keys = zip(raw["ticker"].to_numpy(), meta["date"].map(pos).to_numpy())
    out = []
    for key in keys:
        a = acc.get(key)
        if not a:
            out.append([np.nan, np.nan, 0, 0, np.nan, 0])
            continue
        v = np.array([x for x, _ in a], float)
        today = [x for x, d in a if d]
        out.append([v.mean(), v.min(), (v <= -1).sum(), (v >= 1).sum(), np.mean(today) if today else np.nan, float((v == -2).any())])
    return pd.DataFrame(np.array(out, float), columns=COLS, index=meta.index)


def uni():
    meta, raw = R.load_all("ob_lag1")[0], R.load_all("ob_lag1")[2]
    T = tone_block(meta, raw)
    m = (meta["split"] == "train").to_numpy() & (meta["head1_mask"] == 1).to_numpy()
    d = pd.concat([meta.loc[m, ["date", "label_direction", "excess_return_5d"]], T[m]], axis=1)
    d["yr"] = d["date"].dt.year
    print(f"train {m.sum()} dòng; có tin t−4..t: {(d['tone.n_neg5'] + d['tone.n_pos5'] > 0).mean():.1%} có bài ±; "
          f"có tone_mean5: {d['tone.mean5'].notna().mean():.1%}")
    for c in COLS:
        ic = d.dropna(subset=[c]).groupby("date").apply(
            lambda x: spearmanr(x[c], x["excess_return_5d"]).statistic if x[c].nunique() > 1 and len(x) >= 5 else np.nan).dropna()
        print(f"  IC {c}: TB {ic.mean():+.4f}, t {ic.mean() / ic.std() * np.sqrt(len(ic)):+.2f}, {len(ic)} ngày")
    d["grp"] = pd.cut(d["tone.min5"], [-3, -1.5, -0.5, 0.5, 3], labels=["min=-2", "min=-1", "min=0", "min>0"])
    d.loc[d["tone.mean5"].isna(), "grp"] = np.nan
    d["grp"] = d["grp"].cat.add_categories("không tin").fillna("không tin")
    d["up"], d["down"] = d["label_direction"] == 1, d["label_direction"] == 0
    print(d.groupby("grp", observed=True).agg(n=("up", "size"), UP=("up", "mean"), DOWN=("down", "mean"),
                                             excess=("excess_return_5d", "mean")).round(4))
    print("UP − DOWN theo năm:")
    print(d.groupby(["yr", "grp"], observed=True).apply(lambda x: x["up"].mean() - x["down"].mean()).unstack().round(3))
    d["grpp"] = np.select([d["tone.n_pos5"] > 0, d["tone.mean5"].notna()], ["có bài +", "chỉ bài ≤0"], "không tin")
    print(d.groupby("grpp").agg(n=("up", "size"), UP=("up", "mean"), DOWN=("down", "mean"), excess=("excess_return_5d", "mean")).round(4))


def run_lgb():
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    T = tone_block(meta, raw)
    y_lab = meta["label_direction"].to_numpy()
    y = np.searchsorted(R.B.CLASSES, y_lab)
    dates, exc = meta["date"].to_numpy(), meta["excess_return_5d"].to_numpy()
    rows, prows = [], []
    for base, Xb in {"S_nt": X.drop(columns=["ticker"]), "A_ob": X}.items():
        sc, tname = {}, "T_" + base.split("_")[1]
        for name, F in ((base, Xb), (tname, pd.concat([Xb, T], axis=1))):
            R.XS.assert_allowed(F.columns)
            cat = [c for c in ("ticker", "sector") if c in F]
            for fold in R.B.FOLDS:
                fit, inner, ev = R.B.fold_split(meta, fold)
                w = len(fit) / (3 * np.bincount(y[fit], minlength=3))
                P = 0
                for s in R.SEEDS:
                    d_f = lgb.Dataset(F.iloc[fit], y[fit], weight=w[y[fit]], categorical_feature=cat)
                    d_i = lgb.Dataset(F.iloc[inner], y[inner], weight=w[y[inner]], reference=d_f)
                    b = lgb.train(R.PARAMS | {"seed": s}, d_f, 3000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
                    P = P + b.predict(F.iloc[ev], num_iteration=b.best_iteration) / len(R.SEEDS)
                s_ = P[:, 2] - P[:, 1]
                sc[(name, fold)] = s_
                r = R.B.score(y_lab[ev], P, s_, dates[ev], exc[ev])
                rows.append({"base": base, "variant": name, "fold": fold, "AUC": round(r["AUC_UPDOWN"], 5), "IC": round(r["IC"], 5),
                             "MCC": round(r["MCC"], 5)})
                print(rows[-1], flush=True)
        for fold in R.B.FOLDS:
            ev = R.B.fold_split(meta, fold)[2]
            a, o = sc[(base, fold)], sc[(tname, fold)]
            lo, hi = R.paired_boot(y_lab[ev], dates[ev], o, a)
            prows.append({"variant": tname, "vs": base, "fold": fold,
                          "d_auc": round(R.auc_s(y_lab[ev], o) - R.auc_s(y_lab[ev], a), 5), "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
    pd.DataFrame(rows).to_csv(R.OUT / "tone.csv", index=False)
    p = pd.DataFrame(prows)
    p.to_csv(R.OUT / "tone_paired.csv", index=False)
    print(pd.DataFrame(rows).pivot(index="variant", columns="fold", values="AUC").round(4))
    print(p.to_string(index=False))
    print(p.groupby("variant").d_auc.agg(mean="mean", n_better=lambda x: int((x > 0).sum())))


MKT = ["mkt.tone_mean5", "mkt.tone_today", "mkt.neg_share5", "mkt.n5", "mkt.beta_x_tone5", "mkt.beta_x_neg5"]


def mkt_daily(meta):
    """Sắc thái chung theo ngày (§25): mọi bài của 48 mã có hiệu lực trong t−4..t."""
    g = pd.read_parquet(D / "tone_gemini.parquet")
    g["effective_trade_date"] = pd.to_datetime(g["effective_trade_date"])
    cal = np.sort(meta["date"].unique())
    pos = {t: i for i, t in enumerate(cal)}
    g = g[g["effective_trade_date"].isin(set(cal))]
    g["i"] = g["effective_trade_date"].map(lambda d: pos[np.datetime64(d)])
    rows = []
    for i in range(len(cal)):
        w = g[(g["i"] <= i) & (g["i"] >= i - 4)]
        td = w[w["i"] == i]
        rows.append([w["tone"].mean(), td["tone"].mean() if len(td) else np.nan, (w["tone"] <= -1).mean() if len(w) else np.nan, len(w)])
    return pd.DataFrame(rows, columns=MKT[:4], index=pd.DatetimeIndex(cal))


def mkt_block(meta, X, daily, fit):
    """Cột thị trường + tương tác beta (beta trừ trung vị ngày × z-score theo ngày, TB/độ lệch lấy trên ngày thuộc fit)."""
    M = daily.reindex(meta["date"]).set_axis(meta.index)
    fd = daily.loc[np.unique(meta["date"].to_numpy()[fit])]
    b = X["tech.beta60"] - X["tech.beta60"].groupby(meta["date"]).transform("median")
    for col, src in (("mkt.beta_x_tone5", "mkt.tone_mean5"), ("mkt.beta_x_neg5", "mkt.neg_share5")):
        M[col] = b * (M[src] - fd[src].mean()) / fd[src].std()
    return M


def run_mkt():
    meta, X = R.build("A_ob")
    daily = mkt_daily(meta)
    y_lab = meta["label_direction"].to_numpy()
    y = np.searchsorted(R.B.CLASSES, y_lab)
    dates, exc = meta["date"].to_numpy(), meta["excess_return_5d"].to_numpy()
    # đơn biến, chỉ train: IC trong ngày của beta60 theo tam phân vị sắc thái thị trường
    tr = (meta["split"] == "train").to_numpy() & (meta["head1_mask"] == 1).to_numpy()
    d = pd.DataFrame({"date": dates[tr], "beta": X["tech.beta60"].to_numpy()[tr], "exc": exc[tr]})
    ic = d.groupby("date").apply(lambda x: spearmanr(x["beta"], x["exc"]).statistic if x["beta"].nunique() > 1 and len(x) >= 5 else np.nan)
    ic = pd.DataFrame({"ic": ic, "tone": daily["mkt.tone_mean5"].reindex(ic.index)}).dropna()
    ic["grp"] = pd.qcut(ic["tone"], 3, labels=["bi quan", "giữa", "lạc quan"])
    ic["yr"] = ic.index.year
    print("IC beta60 theo tam phân vị mkt.tone_mean5 (train):")
    print(ic.groupby("grp", observed=True)["ic"].agg(["mean", "count"]).round(4))
    print(ic.groupby(["yr", "grp"], observed=True)["ic"].mean().unstack().round(3))
    print("corr ngày: tone_mean5 ~ IC beta", round(spearmanr(ic["tone"], ic["ic"]).statistic, 3))
    rows, prows = [], []
    for base, Xb in {"S_nt": X.drop(columns=["ticker"]), "A_ob": X}.items():
        sc, mname = {}, "M_" + base.split("_")[1]
        for fold in R.B.FOLDS:
            fit, inner, ev = R.B.fold_split(meta, fold)
            M = mkt_block(meta, X, daily, fit)
            for name, F in ((base, Xb), (mname, pd.concat([Xb, M], axis=1))):
                R.XS.assert_allowed(F.columns)
                cat = [c for c in ("ticker", "sector") if c in F]
                w = len(fit) / (3 * np.bincount(y[fit], minlength=3))
                P = 0
                for s in R.SEEDS:
                    d_f = lgb.Dataset(F.iloc[fit], y[fit], weight=w[y[fit]], categorical_feature=cat)
                    d_i = lgb.Dataset(F.iloc[inner], y[inner], weight=w[y[inner]], reference=d_f)
                    b = lgb.train(R.PARAMS | {"seed": s}, d_f, 3000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
                    P = P + b.predict(F.iloc[ev], num_iteration=b.best_iteration) / len(R.SEEDS)
                s_ = P[:, 2] - P[:, 1]
                sc[(name, fold)] = s_
                r = R.B.score(y_lab[ev], P, s_, dates[ev], exc[ev])
                rows.append({"base": base, "variant": name, "fold": fold, "AUC": round(r["AUC_UPDOWN"], 5), "IC": round(r["IC"], 5),
                             "MCC": round(r["MCC"], 5)})
                print(rows[-1], flush=True)
            lo, hi = R.paired_boot(y_lab[ev], dates[ev], sc[(mname, fold)], sc[(base, fold)])
            prows.append({"variant": mname, "vs": base, "fold": fold, "d_auc": round(R.auc_s(y_lab[ev], sc[(mname, fold)]) -
                          R.auc_s(y_lab[ev], sc[(base, fold)]), 5), "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
    pd.DataFrame(rows).to_csv(R.OUT / "mtone.csv", index=False)
    p = pd.DataFrame(prows)
    p.to_csv(R.OUT / "mtone_paired.csv", index=False)
    print(pd.DataFrame(rows).pivot(index="variant", columns="fold", values="AUC").round(4))
    print(p.to_string(index=False))
    print(p.groupby("variant").d_auc.agg(mean="mean", n_better=lambda x: int((x > 0).sum())))


if __name__ == "__main__":
    {"agree": agree, "uni": uni, "lgb": run_lgb, "mkt": run_mkt}[sys.argv[1]]()
