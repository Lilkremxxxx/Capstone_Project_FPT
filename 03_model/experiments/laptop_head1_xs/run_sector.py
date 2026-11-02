"""Đặc trưng theo ngành (NHAT_KY_LAPTOP.md §41). Phần A mô tả theo ngành; phần B MHS = MHc + 11 cột ngành, so với MHc.

python run_sector.py  ->  results/laptop/head1_xs/{sector_desc.csv, sector_auc.csv, sector_ic.csv, mhs.csv, mhs_paired.csv}
                          + preds/MHS_<fold>.parquet
"""
import json

import numpy as np
import pandas as pd

import run_mh_ext as MX
import run_xs as R

FIT_END_F2023 = "2022-09-08"


def sector_block(meta, F, d):
    """11 cột ngành, chỉ dữ liệu đến hết t. d = run_mh_ext.daily (index = meta.index)."""
    x = pd.DataFrame({"date": meta["date"].to_numpy(), "tk": d["ticker"].loc[meta.index].to_numpy(),
                      "sec": F["sector"].astype(int).to_numpy(), "r": d["r"].loc[meta.index].to_numpy(),
                      "fnet": F["tech.fnet5"].to_numpy(), "vol": F["tech.volratio"].to_numpy()}, index=meta.index)
    x = x.sort_values(["tk", "date"])
    for k in (5, 20, 60):
        x[f"c{k}"] = x.groupby("tk")["r"].transform(lambda s: s.rolling(k, min_periods=k).sum())
    x["pos5"] = (x["c5"] > 0).astype(float).where(x["c5"].notna())
    x = x.loc[meta.index]
    gd, gs = x.groupby("date"), x.groupby(["date", "sec"])
    out = pd.DataFrame(index=meta.index)
    for k in (5, 20, 60):
        out[f"sec.ret{k}"] = gs[f"c{k}"].transform("mean") - gd[f"c{k}"].transform("mean")
    out["sec.br5"] = gs["pos5"].transform("mean")
    out["sec.disp20"] = gs["c20"].transform("std")
    out["sec.fnet"] = gs["fnet"].transform("mean") - gd["fnet"].transform("mean")
    out["sec.vol"] = gs["vol"].transform("mean") - gd["vol"].transform("mean")
    t = out[["sec.ret5"]].assign(date=x["date"], sec=x["sec"]).drop_duplicates(["date", "sec"])
    t["sec.rank5"] = t.groupby("date")["sec.ret5"].rank(pct=True)
    out["sec.rank5"] = x[["date", "sec"]].merge(t[["date", "sec", "sec.rank5"]], how="left", on=["date", "sec"])["sec.rank5"].to_numpy()
    lead = t.pivot(index="date", columns="sec", values="sec.ret5")
    out["lead.bank5"] = x["date"].map(lead[1]).to_numpy()   # sector_id 1 = banking
    out["lead.fin5"] = x["date"].map(lead[4]).to_numpy()    # sector_id 4 = financials
    out["stk.sec_rank20"] = gs["c20"].rank(pct=True)
    return out


def pit_check(meta, F, d, full, n=4):
    days = np.sort(meta["date"].unique())
    for D in np.random.default_rng(0).choice(days[80:], n, replace=False):
        keep = (meta["date"] <= D).to_numpy()
        part = sector_block(meta[keep], F[keep], d.loc[meta.index[keep]])
        at = (meta["date"][keep] == D).to_numpy()
        assert np.allclose(part[at].to_numpy(float), full[keep][at].to_numpy(float), equal_nan=True), f"PIT lỗi {D}"
    print("PIT ok", flush=True)


def part_a(meta, F, S, names):
    sec = F["sector"].astype(int).map(lambda i: names[i]).to_numpy()
    y, exc, dates = meta["label_direction"].to_numpy(), meta["excess_return_5d"].to_numpy(), meta["date"].to_numpy()
    tr = (meta["split"] == "train").to_numpy() & (meta["head1_mask"] == 1).to_numpy()
    desc = pd.DataFrame({"sec": sec[tr], "y": y[tr], "exc": exc[tr]}).groupby("sec").agg(
        n=("y", "size"), UP=("y", lambda v: (v == 1).mean()), DOWN=("y", lambda v: (v == 0).mean()),
        FLAT=("y", lambda v: (v == -1).mean()), exc_mean=("exc", "mean"), exc_std=("exc", "std")).round(4)
    desc.to_csv(R.OUT / "sector_desc.csv")
    print(desc.to_string(), flush=True)
    rows = []
    for fold in R.B.FOLDS:
        ev = R.B.fold_split(meta, fold)[2]
        s = pd.read_parquet(R.OUT / "preds" / f"XMH_{fold}.parquet").set_index("sample_id").loc[meta["sample_id"].to_numpy()[ev], "score"].to_numpy()
        for n_ in np.unique(sec[ev]):
            m = sec[ev] == n_
            rows.append({"fold": fold, "sec": n_, "AUC": round(R.auc_s(y[ev][m], s[m]), 4), "n": int(m.sum())})
    t = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "label_direction", "head1_mask"], filters=[("split", "==", "test")])
    t = t[t["head1_mask"] == 1].set_index("sample_id")
    p = pd.read_parquet(R.OUT / "preds" / "XMH_Ftest.parquet").set_index("sample_id").join(t, how="inner")
    sec_of = dict(zip(R.load_all("ob_lag1")[2]["ticker"], sec))  # mã -> ngành (cố định)
    p["sec"] = [sec_of[i.rsplit("_", 1)[0]] for i in p.index]
    for n_, g in p.groupby("sec"):
        rows.append({"fold": "Ftest", "sec": n_, "AUC": round(R.auc_s(g["label_direction"].to_numpy(), g["score"].to_numpy()), 4), "n": len(g)})
    a = pd.DataFrame(rows)
    a.to_csv(R.OUT / "sector_auc.csv", index=False)
    print(a.pivot(index="sec", columns="fold", values="AUC")[["F2023", "F2024", "Fval", "Ftest"]].to_string(), flush=True)
    early = (dates < np.datetime64(FIT_END_F2023)) & (meta["head1_mask"] == 1).to_numpy()
    ic = {c: round(R.B.daily_ic(dates[early], S[c].to_numpy()[early], exc[early]), 4) for c in names_b(S)}
    pd.Series(ic, name="IC_fit_F2023").to_csv(R.OUT / "sector_ic.csv")
    print("IC trong ngày (giai đoạn fit F2023):", ic, flush=True)


def names_b(S):
    return [c for c in S.columns if not c.startswith("lead.")]  # lead.* giống nhau trong ngày: IC trong ngày không xác định


def main():
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    F = X.drop(columns=["ticker"])
    d = MX.daily(meta, raw)
    S = sector_block(meta, F, d)
    pit_check(meta, F, d, S)
    names = json.load(open(R.B.tokens_path("ob_lag1")[0].parent / "token_spec.json"))["vocab"]["sector"]
    part_a(meta, F, S, names)
    FS = pd.concat([F, S], axis=1)
    R.XS.assert_allowed(FS.columns)
    sig = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "sigma_idio60"], filters=R.B.NO_TEST)
    assert sig["sample_id"].tolist() == meta["sample_id"].tolist()
    L = MX.labels(meta, d, pd.Series(sig["sigma_idio60"].to_numpy(), index=meta.index), (1, 2, 3, 4, 5), False)
    y5, dates = meta["label_direction"].to_numpy(), meta["date"].to_numpy()
    pos = meta["date"].map({t: i for i, t in enumerate(np.sort(meta["date"].unique()))}).to_numpy()
    rows, prows = [], []
    for fold in R.B.FOLDS:
        fit0, inner0, ev = R.B.fold_split(meta, fold)
        de, ids = dates[ev], meta["sample_id"].to_numpy()[ev]
        rk = []
        for h in range(1, 6):
            ok = L[h] != -9
            fit = fit0[ok[fit0] & (pos[fit0] + h < pos[inner0].min())]
            inner = inner0[ok[inner0] & (pos[inner0] + h < pos[ev].min())]
            y = np.searchsorted(R.B.CLASSES, np.where(ok, L[h], -1))
            s_ = MX.fit_score(FS, y, fit, inner, ev)
            rk.append(pd.Series(s_).groupby(de).rank(pct=True).to_numpy())
            rows.append({"variant": f"MHS_H{h}", "fold": fold, "AUC": round(R.auc_s(y5[ev], s_), 5)})
            print(rows[-1], flush=True)
        sc = {"MHS": np.mean(rk, 0), "MHc": pd.read_parquet(R.OUT / "preds" / f"XMH_{fold}.parquet").set_index("sample_id").loc[ids, "score"].to_numpy()}
        pd.DataFrame({"sample_id": ids, "score": sc["MHS"]}).to_parquet(R.OUT / "preds" / f"MHS_{fold}.parquet", index=False)
        for k, v in sc.items():
            rows.append({"variant": k, "fold": fold, "AUC": round(R.auc_s(y5[ev], v), 5)})
        lo, hi = R.paired_boot(y5[ev], de, sc["MHS"], sc["MHc"])
        prows.append({"variant": "MHS", "vs": "MHc", "fold": fold, "d_auc": round(R.auc_s(y5[ev], sc["MHS"]) - R.auc_s(y5[ev], sc["MHc"]), 5),
                      "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
        print(prows[-1], flush=True)
    pd.DataFrame(rows).to_csv(R.OUT / "mhs.csv", index=False)
    p = pd.DataFrame(prows)
    p.to_csv(R.OUT / "mhs_paired.csv", index=False)
    t = pd.DataFrame(rows).pivot(index="variant", columns="fold", values="AUC")[["F2023", "F2024", "Fval"]]
    t["mean"], t["min"] = t.mean(1), t.min(1)
    print(t.round(4).to_string())
    print(p.to_string(index=False))
    print("TB", round(p.d_auc.mean(), 5), "số fold tốt hơn", int((p.d_auc > 0).sum()))


if __name__ == "__main__":
    main()
