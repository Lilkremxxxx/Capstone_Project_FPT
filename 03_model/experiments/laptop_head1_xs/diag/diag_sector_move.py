import numpy as np, pandas as pd, run_xs as R, run_mh_ext as MX
meta, X = R.build("A_ob"); raw = R.load_all("ob_lag1")[2]
d = MX.daily(meta, raw).loc[meta.index]
x = pd.DataFrame({"date": meta["date"], "sec": X["sector"].astype(int), "r": 100 * d["r"], "y": meta["label_direction"],
                  "exc": meta["excess_return_5d"], "ok": (meta["head1_mask"] == 1) & (meta["split"] == "train")})
g = x.groupby(["date", "sec"])["r"]
x["sec_loo"] = (g.transform("sum") - x["r"]) / (g.transform("count") - 1)      # TB ngành không tính chính mã
x["mkt"] = x.groupby("date")["r"].transform("mean")
x = x[x.ok & x.sec_loo.notna()]
def grp(r):
    s, k = r["r"], r["sec_loo"]
    if s <= -2:
        return "1 mã giảm ≥2%, ngành cũng giảm ≥1%" if k <= -1 else ("2 mã giảm ≥2%, ngành đi ngang (±1%)" if k < 1 else "3 mã giảm ≥2%, ngành tăng ≥1%")
    if s >= 2:
        return "4 mã tăng ≥2%, ngành cũng tăng ≥1%" if k >= 1 else ("5 mã tăng ≥2%, ngành đi ngang (±1%)" if k > -1 else "6 mã tăng ≥2%, ngành giảm ≥1%")
    return "7 mã trong ±2%"
x["g"] = x.apply(grp, axis=1)
x["yr"] = x["date"].dt.year
t = x.groupby("g").agg(n=("y", "size"), UP=("y", lambda v: (v == 1).mean()), DOWN=("y", lambda v: (v == 0).mean()),
                       exc5=("exc", "mean"), exc5_med=("exc", "median"))
print(t.round(3).to_string())
print((x.groupby(["g", "yr"])["exc"].mean().unstack().round(2)).to_string())
