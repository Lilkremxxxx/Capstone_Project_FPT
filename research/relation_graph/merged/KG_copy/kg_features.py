"""Đặc trưng hàng xóm từ đồ thị (NHAT_KY §47, §47b, §47h). Chỉ dùng dữ liệu <= t. Không đọc nhãn.

block(env, graph) -> DataFrame (index = meta.index). graph: "real" | "C1:<seed>" | "C2" | "C3" | "C4".
Dùng lại: run_xs.build/load_all, run_mh_ext.daily (laptop_head1_xs), build_graph.edges48 (KG).
"""
import hashlib
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

KG = Path(__file__).resolve().parent
XS = Path("D:/Learning/FPT/Semester 9/AI Capstone/New_method_training/Seperate_task/laptop_head1_xs")  # [PC1 copy fix] was KG.parent / ...
sys.path[:0] = [str(KG), str(XS), str(XS.parent / "laptop_head1")]
import build_graph as G  # noqa: E402
import run_mh_ext as MX  # noqa: E402
import run_xs as R  # noqa: E402

G1, G2 = {"own", "co"}, {"credit", "trade", "coop", "deal", "legal", "compete"}
SIGN = {"own": 1, "co": 1, "credit": 1, "compete": -1}
BASE = ("ret1", "ret5", "ret20", "fnet5", "volratio", "news5", "neg5", "pos5", "gap5")


def env():
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    F = X.drop(columns=["ticker"])
    d = MX.daily(meta, raw)
    days = np.sort(meta["date"].unique())
    tk = sorted(raw["ticker"].unique())
    ix = {t: i for i, t in enumerate(tk)}
    row = meta["date"].map({x: i for i, x in enumerate(days)}).to_numpy()
    col = raw["ticker"].map(ix).to_numpy()

    def panel(v):
        a = np.full((len(days), len(tk)), np.nan)
        a[row, col] = np.asarray(v, float)
        return a
    r = panel(d.loc[meta.index, "r"])
    dm = lambda a: a - np.nanmean(a, axis=1, keepdims=True)
    roll = lambda k: pd.DataFrame(r).rolling(k, min_periods=k).sum().to_numpy()
    P = {f"ret{k}": dm(roll(k)) for k in (1, 5, 20)}
    P["fnet5"], P["volratio"] = panel(F["tech.fnet5"]), panel(F["tech.volratio"])
    # bài chủ thể B: useful, được gán cho B; phiên hiệu lực i dùng cho t = i..i+4
    a = pd.read_parquet(KG / "data/article_entity.parquet")
    a = a[a.is_assigned & a.article_useful & a.in_universe]
    cnt = np.zeros((len(days), len(tk)))
    pos = {pd.Timestamp(x).strftime("%Y-%m-%d"): i for i, x in enumerate(days)}
    di = a.effective_trade_date.astype(str).str[:10].map(pos)
    for i, t in zip(di[di.notna()].astype(int), a.ticker[di.notna()]):
        cnt[i:i + 5, ix[t]] += 1
    P["news5"] = cnt
    tf = KG.parent / "tone/tone_gemini.parquet"  # [PC1 copy fix] was R.TASK / "data/news_tone/..."; copy of minipc Bao_cao/Gui_Bang/tone_gemini.parquet
    if not tf.exists():  # [PC1 copy fix] tone file exists only on Nam's laptop; only graph="none" may run without it
        print("CẢNH BÁO: thiếu", tf, "-> neg5/pos5 = NaN; chỉ chạy được none", flush=True)
        P["neg5"] = P["pos5"] = np.full((len(days), len(tk)), np.nan)
    tone = pd.read_parquet(tf) if tf.exists() else None
    for name, ok in (() if tone is None else (("neg5", tone.tone <= -1), ("pos5", tone.tone >= 1))):
        m = np.zeros((len(days), len(tk)))
        s = tone[ok]
        j = s.effective_trade_date.astype(str).str[:10].map(pos)
        for i, t in zip(j[j.notna()].astype(int), s.ticker[j.notna()]):
            m[i:i + 5, ix[t]] += 1
        P[name] = m
    brent = np.full(len(days), np.nan)
    brent[row] = F["macro.brent_ret5"].to_numpy()
    fz = KG / "data/frozen_merged_2026-12-02/edge_events.parquet"  # [PC1 retrain] was data/frozen_2026-12-02 (Nam); merged graph, hash fb52ff51 in its SHA256.txt
    assert hashlib.sha256(fz.read_bytes()).hexdigest() == (fz.parent / "SHA256.txt").read_text().split()[0], "đồ thị không còn là bản đóng băng"
    ev = pd.read_parquet(fz)
    return {"meta": meta, "F": F, "X": X, "raw": raw, "d": d, "days": days, "tk": tk, "ix": ix, "row": row, "col": col, "P": P, "r": r, "brent": brent, "ev": ev,
            "sector": F["sector"].astype(int).to_numpy()}


def rewire(ev, seed):
    """C1: đổi đầu cạnh giữ bậc của từng mã trên tập cặp (có trùng loại), giữ ngày và loại của bằng chứng."""
    z = ev[(ev.in_u == 2)].copy()
    P = sorted(set(zip(z.x, z.y)))
    cur, has = [list(p) for p in P], set(P)
    rng = np.random.default_rng(seed)
    n = 0
    while n < 20 * len(P):
        n += 1
        i, j = rng.choice(len(P), 2, replace=False)
        (a, b), (c, d) = cur[i], cur[j]
        if rng.random() < .5:
            c, d = d, c
        e1, e2 = tuple(sorted((a, d))), tuple(sorted((c, b)))
        if a == d or c == b or e1 in has or e2 in has or e1 == e2:
            continue
        has -= {tuple(sorted(cur[i])), tuple(sorted(cur[j]))}
        has |= {e1, e2}
        cur[i], cur[j] = list(e1), list(e2)
    mp = {p: tuple(c) for p, c in zip(P, cur)}
    z["x"], z["y"] = zip(*[mp[(x, y)] for x, y in zip(z.x, z.y)])
    return pd.concat([z, ev[ev.in_u != 2]])


def adj(E, t, graph, cache):
    """Ma trận trọng số [G1, G2] và ma trận dấu tại phiên t."""
    n, ix = len(E["tk"]), E["ix"]
    W = {g: np.zeros((n, n)) for g in ("g1", "g2", "sg")}
    if graph == "real" or graph.startswith("C1"):
        ev = cache.setdefault("ev", E["ev"] if graph == "real" else rewire(E["ev"], int(graph[3:])))
        for (a, b), L in G.edges48(ev, t).items():
            i, j = ix[a], ix[b]
            for ty, _, w in L:
                g = "g1" if ty in G1 else "g2" if ty in G2 else None
                if g:
                    W[g][i, j] = W[g][j, i] = max(W[g][i, j], w)
                if ty in SIGN:
                    W["sg"][i, j] = W["sg"][j, i] = SIGN[ty] * w
        return W
    k = int(sum(len({1 for ty, _, w in L if ty in G1 | G2}) > 0 for L in G.edges48(E["ev"], t).values())) or 1
    if graph == "C2":
        sc = cache.setdefault("sc", dict(zip(E["col"], E["sector"])))
        M = np.array([[float(sc[i] == sc[j] and i != j) for j in range(n)] for i in range(n)])
    elif graph == "C3":
        i = int(np.searchsorted(E["days"], np.datetime64(t)))
        c = pd.DataFrame(E["r"][max(0, i - 59):i + 1]).corr(min_periods=40).to_numpy().copy()  # [PC1 copy fix] pandas here returns a read-only array; copy only, same values
        c[np.eye(n, dtype=bool) | np.isnan(c)] = -2
        iu = np.triu_indices(n, 1)
        top = np.argsort(-c[iu])[:k]
        M = np.zeros((n, n))
        M[iu[0][top], iu[1][top]] = M[iu[1][top], iu[0][top]] = 1
    else:  # C4 đồng nhắc 180 phiên
        M = cache.setdefault("co", comention(E))
        j = int(np.searchsorted(E["days"], np.datetime64(t)))
        s = M[max(0, j - 180):j + 1].sum(0)
        iu = np.triu_indices(n, 1)
        top = np.argsort(-s[iu])[:k]
        M = np.zeros((n, n))
        M[iu[0][top], iu[1][top]] = M[iu[1][top], iu[0][top]] = 1
    return {"g1": M, "g2": M, "sg": M}


def comention(E):
    a = pd.read_parquet(KG / "data/article_entity.parquet")
    a = a[a.in_universe & (a.by_llm | a.is_assigned) & a.article_useful]
    pos = {pd.Timestamp(x).strftime("%Y-%m-%d"): i for i, x in enumerate(E["days"])}
    S = np.zeros((len(E["days"]), len(E["tk"]), len(E["tk"])), dtype=np.float32)
    for (d, _), s in a.groupby([a.effective_trade_date.astype(str).str[:10], "url"]).ticker:
        u = sorted(set(s))
        if d in pos and 2 <= len(u) <= 5:
            for x, y in itertools.combinations(u, 2):
                S[pos[d], E["ix"][x], E["ix"][y]] += 1
                S[pos[d], E["ix"][y], E["ix"][x]] += 1
    return S


def block(E, graph, days=None):
    """Đặc trưng cho mọi dòng; days giới hạn các phiên cần tính (dùng cho kiểm PIT)."""
    if graph == "none":                       # kiểm tái lập MHc: không thêm cột nào
        return pd.DataFrame(index=E["meta"].index)
    assert not np.isnan(E["P"]["neg5"]).all(), "thiếu tone_gemini: không được chạy biến thể có đồ thị"  # [PC1 copy fix]
    n, T = len(E["tk"]), len(E["days"])
    cache = {}
    use = range(T) if days is None else days
    names = [f"kg.{g}.{b}" for g in ("g1", "g2") for b in BASE] + ["kg.sgn_neg5", "kg.oil5"]
    A = {c: np.full((T, n), np.nan) for c in names}
    for i in use:
        t = str(pd.Timestamp(E["days"][i]).date())
        W = adj(E, t, graph, cache)
        for g in ("g1", "g2"):
            for b in BASE[:-1]:
                v = E["P"][b][i]
                ok = ~np.isnan(v)
                w = W[g][:, ok]
                s = w.sum(1)
                A[f"kg.{g}.{b}"][i] = np.where(s > 0, (w @ np.nan_to_num(v[ok])) / np.where(s > 0, s, 1), np.nan)
            A[f"kg.{g}.gap5"][i] = E["P"]["ret5"][i] - A[f"kg.{g}.ret5"][i]
        z = np.abs(W["sg"]).sum(1)
        A["kg.sgn_neg5"][i] = np.where(z > 0, (W["sg"] @ (E["P"]["neg5"][i] - E["P"]["pos5"][i])) / np.where(z > 0, z, 1), np.nan)
        oil = G.active(E["ev"], t)
        oil = oil[(oil.type == "input") & (oil.kb == "oil") | (oil.type == "input") & (oil.ka == "oil")]
        for r in oil.itertuples():
            x = r.x if r.x in E["ix"] else r.y
            if x in E["ix"] and r.sign in "+-" and r.sign != "?":
                A["kg.oil5"][i, E["ix"][x]] = (1 if r.sign == "+" else -1) * E["brent"][i]
    return pd.DataFrame({c: a[E["row"], E["col"]] for c, a in A.items()}, index=E["meta"].index)


if __name__ == "__main__":
    E = env()
    print("phiên", len(E["days"]), "mã", len(E["tk"]), "cạnh bằng chứng", len(E["ev"]))
    ev0 = E["ev"]
    for D in np.random.default_rng(1).choice(np.arange(300, len(E["days"])), 3, replace=False):
        full = block(E, "real", [D])
        cut = {**E, "ev": ev0[ev0.valid_from <= str(pd.Timestamp(E["days"][D]).date())],
               "P": {k: np.vstack([v[:D + 1], np.full((len(v) - D - 1, v.shape[1]), np.nan)]) for k, v in E["P"].items()}}
        part = block(cut, "real", [D])
        m = E["row"] == D
        assert np.allclose(full[m].to_numpy(float), part[m].to_numpy(float), equal_nan=True), D
    print("PIT ok")
