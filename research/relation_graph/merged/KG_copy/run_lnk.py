"""§48: MHL = MHc + đặc trưng tin theo cách gắn mã cũ / mới. python KG/run_lnk.py check | old new
Khung như run_kg.py. Không đọc test."""
import sys

import numpy as np
import pandas as pd

import kg_features as K

MX, R = K.MX, K.R
COLS = ["n1", "n5", "n20", "title5", "tone5", "neg5", "pos5"]


def links(kind):
    a = pd.read_parquet(K.KG / "data/frozen_2026-12-02/article_entity.parquet")
    if kind == "alias":  # [PC1 retrain] Nam's frozen rows + 300 links via subsidiary alias (already limited to each alias's valid dates); rules of "new" applied to the union
        a = pd.read_parquet(K.KG.parent / "article_entity_alias.parquet")
        a["by_text"] = a.by_text | a.via_alias.notna()
    a = a[a.in_universe]
    if kind == "old":
        a = a[a.is_assigned & a.article_useful]
    else:
        n = a[a.is_assigned | a.by_llm | a.by_text].groupby("article_id").ticker.nunique()
        a = a[(a.is_assigned | a.by_llm | a.by_text) & (a.article_useful | a.in_title) & (a.article_id.map(n) <= 5)]
    assert not a.duplicated(["article_id", "ticker"]).any()  # [PC1 retrain]
    t = pd.read_parquet(K.KG.parent / "tone/tone_gemini.parquet", columns=["article_id", "tone"]).drop_duplicates("article_id")  # [PC1 retrain] was R.TASK/data/news_tone (not on PC1); same copy that reproduced MHK
    return a[["article_id", "ticker", "effective_trade_date", "in_title"]].merge(t, on="article_id", how="left")


def block(E, kind, upto=None):
    T, n = len(E["days"]), len(E["tk"])
    pos = {pd.Timestamp(x).strftime("%Y-%m-%d"): i for i, x in enumerate(E["days"])}
    a = links(kind)
    d = a.effective_trade_date.astype(str).str[:10]
    if upto is not None:
        a, d = a[d <= upto], d[d <= upto]
    i = d.map(pos)
    a, i = a[i.notna()], i[i.notna()].astype(int).to_numpy()
    j = a.ticker.map(E["ix"]).to_numpy()
    tone = a.tone.to_numpy(float)

    def day(w):
        z = np.zeros((T, n))
        np.add.at(z, (i, j), w)
        return z
    roll = lambda z, k: pd.DataFrame(z).rolling(k, min_periods=1).sum().to_numpy()
    one, has = np.ones(len(a)), ~np.isnan(tone)
    s, c = roll(day(np.where(has, tone, 0)), 5), roll(day(has.astype(float)), 5)
    P = {"n1": day(one), "n5": roll(day(one), 5), "n20": roll(day(one), 20), "title5": roll(day(a.in_title.to_numpy(float)), 5),
         "tone5": np.where(c > 0, s / np.where(c > 0, c, 1), np.nan),
         "neg5": roll(day((has & (tone <= -1)).astype(float)), 5), "pos5": roll(day((has & (tone >= 1)).astype(float)), 5)}
    return pd.DataFrame({f"lnk.{k}": P[k][E["row"], E["col"]] for k in COLS}, index=E["meta"].index)


if __name__ == "__main__":
    E = K.env()
    if sys.argv[1] == "check":
        for kind in ("old", "new"):
            full = block(E, kind)
            print(kind, "dòng có bài trong phiên %.3f, 5 phiên %.3f; TB bài/5 phiên %.2f" % ((full["lnk.n1"] > 0).mean(), (full["lnk.n5"] > 0).mean(), full["lnk.n5"].mean()))
            for D in np.random.default_rng(2).choice(np.arange(200, len(E["days"])), 20, replace=False):
                part = block(E, kind, pd.Timestamp(E["days"][D]).strftime("%Y-%m-%d"))
                m = E["row"] == D
                assert np.allclose(full[m].to_numpy(float), part[m].to_numpy(float), equal_nan=True), (kind, D)
        print("PIT ok, 20 phiên mỗi bộ")
        sys.exit()
    meta, F = E["meta"], E["F"]
    sig = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "sigma_idio60"], filters=R.B.NO_TEST)
    assert sig["sample_id"].tolist() == meta["sample_id"].tolist()
    L = MX.labels(meta, E["d"], pd.Series(sig["sigma_idio60"].to_numpy(), index=meta.index), (1, 2, 3, 4, 5), False)
    y5, dates = meta["label_direction"].to_numpy(), meta["date"].to_numpy()
    pos = meta["date"].map({t: i for i, t in enumerate(np.sort(meta["date"].unique()))}).to_numpy()
    OUT = K.KG.parent / "results_retrain"  # [PC1 retrain] was R.OUT (live tree)
    (OUT / "preds").mkdir(parents=True, exist_ok=True)
    for kind in sys.argv[1:]:
        rows = []  # [PC1 retrain] AUC + paired CI vs MHc, same calls as run_kg.py
        FS = pd.concat([F, block(E, kind)], axis=1)
        R.XS.assert_allowed(FS.columns)
        for fold in R.B.FOLDS:
            fit0, inner0, ev = R.B.fold_split(meta, fold)
            rk = []
            for h in range(1, 6):
                ok = L[h] != -9
                fit = fit0[ok[fit0] & (pos[fit0] + h < pos[inner0].min())]
                inner = inner0[ok[inner0] & (pos[inner0] + h < pos[ev].min())]
                rk.append(pd.Series(MX.fit_score(FS, np.searchsorted(R.B.CLASSES, np.where(ok, L[h], -1)), fit, inner, ev)).groupby(dates[ev]).rank(pct=True).to_numpy())
            ids, de, s = meta["sample_id"].to_numpy()[ev], dates[ev], np.mean(rk, 0)
            pd.DataFrame({"sample_id": ids, "score": s}).to_parquet(OUT / "preds" / f"MHL_{kind}_{fold}.parquet", index=False)
            base = pd.read_parquet(K.KG / "results/preds" / f"XMH_{fold}.parquet").set_index("sample_id").loc[ids, "score"].to_numpy()
            a, b = R.auc_s(y5[ev], s), R.auc_s(y5[ev], base)
            lo, hi = R.paired_boot(y5[ev], de, s, base)
            rows.append({"kind": kind, "fold": fold, "AUC": round(a, 5), "AUC_MHc": round(b, 5), "d_auc": round(a - b, 5), "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
            print(kind, fold, "xong", flush=True)
        f = OUT / "mhl.csv"
        pd.DataFrame(rows).to_csv(f, mode="a", header=not f.exists(), index=False)
