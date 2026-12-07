"""§48b: tin tone -2 của A có lan sang B nối với A không. Chỉ dòng trước 08/09/2022. python KG/event_study.py -> data/event_study.csv"""
import numpy as np
import pandas as pd

import kg_features as K
import run_lnk as N

R = K.R
E = K.env()
meta, days, ix, n = E["meta"], E["days"], E["ix"], len(E["tk"])
T = int(np.searchsorted(days, np.datetime64("2022-09-08")))
Y = np.full((len(days), n), np.nan)
ok = (meta["head1_mask"] == 1).to_numpy()
Y[E["row"][ok], E["col"][ok]] = meta["excess_return_5d"].to_numpy()[ok]
own = np.zeros((len(days), n), bool)
own[E["row"], E["col"]] = N.block(E, "new")["lnk.n1"].to_numpy() > 0
pos = {pd.Timestamp(x).strftime("%Y-%m-%d"): i for i, x in enumerate(days)}
a = N.links("old")
a = a[a.tone <= -2]
i = a.effective_trade_date.astype(str).str[:10].map(pos)
ev = sorted({(int(d), ix[t]) for d, t in zip(i[i.notna()], a.ticker[i.notna()]) if d < T})
print("biến cố (A, t):", len(ev), "| số phiên:", len({d for d, _ in ev}))


def pairs(graph, cache, only=None):
    W, out = {}, set()
    for d, A in ev:
        if d not in W:
            w = K.adj(E, str(pd.Timestamp(days[d]).date()), graph, cache)
            W[d] = (w["g1"] + w["g2"] if only is None else w[only]) > 0
        out |= {(d, int(B)) for B in np.flatnonzero(W[d][A]) if B != A and not own[d, B] and not np.isnan(Y[d, B])}
    return out


def stat(name, S):
    if not S:
        return {"graph": name, "n": 0}
    z = pd.DataFrame(list(S), columns=["d", "B"])
    z["y"] = Y[z.d, z.B]
    g = z.groupby("d").y.agg(["sum", "count"]).to_numpy()
    rng = np.random.default_rng(0)
    bs = [(lambda s: s[:, 0].sum() / s[:, 1].sum())(g[rng.integers(0, len(g), len(g))]) for _ in range(1000)]
    return {"graph": name, "n": len(z), "days": len(g), "mean_excess5": z.y.mean(), "lo": np.percentile(bs, 2.5), "hi": np.percentile(bs, 97.5),
            "median": z.y.median(), "share_neg": (z.y < 0).mean()}


res = [stat("that", pairs("real", {})), stat("that G1 (own, co)", pairs("real", {}, "g1")), stat("that G2 (credit, trade...)", pairs("real", {}, "g2"))]
c1 = [pairs(f"C1:{s}", {}) for s in range(1, 6)]
res += [stat(f"C1 xao seed {s}", p) for s, p in enumerate(c1, 1)]
res += [stat("C1 gop 5 seed", [x for p in c1 for x in sorted(p)])]
res += [stat("C2 cung nganh", pairs("C2", {})), stat("C3 tuong quan", pairs("C3", {})), stat("C4 dong nhac", pairs("C4", {}))]
real = pairs("real", {})
src = {(d, A) for d, A in ev}
res.append(stat("moi B khong noi, cung ngay", {(d, B) for d in {d for d, _ in ev} for B in range(n)
                                               if (d, B) not in real and (d, B) not in src and not own[d, B] and not np.isnan(Y[d, B])}))
res.append(stat("chinh A", {(d, A) for d, A in ev if not np.isnan(Y[d, A])}))
t = pd.DataFrame(res)
t.to_csv(K.KG / "data/event_study.csv", index=False)
print(t.round(4).to_string(index=False))
