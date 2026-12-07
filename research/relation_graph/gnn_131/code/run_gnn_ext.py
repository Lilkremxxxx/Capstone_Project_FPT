"""Mở rộng mã (48 + 83 mã HOSE của §40) + đồ thị quan hệ → LightGBM / GNN (NHAT_KY_LAPTOP.md §49, luật chốt trước).

python run_gnn_ext.py prep            -> results/laptop/head1_xs/gnn_ext/prep.pkl (dòng, nhãn, fold, kề theo ngày, cột hàng xóm)
python run_gnn_ext.py lgb P | NB_G | NB_C1_0 | NB_C1_1 | NB_C1_2 | NB_C2 | NB_C3
python run_gnn_ext.py gnn none | G | C1_0 | C1_1 | C1_2 | C2 | C3
python run_gnn_ext.py report          -> gnn_ext/{auc.csv, paired.csv, desc.csv}
Dùng lại: run_xs (build, fold_split, auc_s, paired_boot), run_mh_ext (daily, labels), run_mhx (ext_frame, ext_grid, fit_score),
KG/build_graph.edges48, KG/kg_features.rewire. GAT tự viết bằng torch (người dùng chốt: không thêm torch_geometric).
"""
import hashlib
import json
import pickle
import sys
import time

import numpy as np
import pandas as pd

import run_mh_ext as MX
import run_mhx as HX
import run_xs as R

KG = R.TASK.parents[1] / "KG"
sys.path.insert(0, str(KG))
import build_graph as G  # noqa: E402
import kg_features as K  # noqa: E402

OUT = R.OUT / "gnn_ext"
PRICE = ("tech.", "trade.", "macro.", "cal.")
GRAPHS = ["G", "C1_0", "C1_1", "C1_2", "C2", "C3"]
NB = ("ret1", "ret5", "ret20", "fnet5", "volratio")
HS = (1, 2, 3, 4, 5)


def load_graph():
    gd = KG / "data/ext_graph"
    p = gd / "edge_events_U.parquet"
    assert hashlib.sha256(p.read_bytes()).hexdigest() == (gd / "SHA256.txt").read_text().split()[0], "đồ thị không còn là bản đóng băng"
    U = json.loads((gd / "U.json").read_text())
    G.V.U = U["U"]
    return pd.read_parquet(p), U


def pairs_at(ev, t):
    return {p: max(w for _, _, w in L) for p, L in G.edges48(ev, t).items()}


def prep():
    t0 = time.time()
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    F = X.drop(columns=["ticker"])
    d = MX.daily(meta, raw)
    sig = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "sigma_idio60"], filters=R.B.NO_TEST)
    assert sig["sample_id"].tolist() == meta["sample_id"].tolist()
    L = MX.labels(meta, d, pd.Series(sig["sigma_idio60"].to_numpy(), index=meta.index), HS, False)
    e, Xe, Le = HX.ext_frame(meta, F, d)
    ev, U = load_graph()
    tk = U["U"]
    assert set(e["ticker"]) == set(U["ext"]) and set(raw["ticker"]) == set(U["base"])
    cols = [c for c in F.columns if c.startswith(PRICE)] + ["sector"]
    k48 = (meta["head1_mask"] == 1).to_numpy()
    Xc = pd.concat([F.loc[k48, cols], Xe[cols]], ignore_index=True)
    Lc = {h: np.r_[np.asarray(L[h])[k48], Le[h]] for h in HS}
    y5 = np.r_[meta["label_direction"].to_numpy()[k48], e["label_direction"].to_numpy()]
    tick = np.r_[raw["ticker"].to_numpy()[k48], e["ticker"].to_numpy()]
    date = np.r_[meta["date"].to_numpy()[k48], e["date"].to_numpy()]
    sid = np.r_[meta["sample_id"].to_numpy()[k48], e["sample_id"].to_numpy()]
    grp = np.r_[np.zeros(k48.sum(), int), np.ones(len(e), int)]
    days = np.sort(meta["date"].unique())
    pos = {x: i for i, x in enumerate(days)}
    ix = {t: i for i, t in enumerate(tk)}
    di = np.array([pos[x] for x in date])
    ti = np.array([ix[t] for t in tick])
    T, N = len(days), len(tk)
    # fold: tập ngày lấy từ fold_split của 48 mã; dòng mã ngoài theo cùng ngày; purge theo h như run_mhx
    folds = {}
    for fold in R.B.FOLDS:
        fit0, inner0, evr = R.B.fold_split(meta, fold)
        pm = meta["date"].map(pos).to_numpy()
        fd, idd, edd = set(pm[fit0]), set(pm[inner0]), set(pm[evr])
        i0, e0 = min(idd), min(edd)
        f = {"ev": np.flatnonzero(np.isin(di, list(edd)))}
        for h in HS:
            ok = Lc[h] != -9
            f[f"fit{h}"] = np.flatnonzero(ok & np.isin(di, list(fd)) & (di + h < i0))
            f[f"inner{h}"] = np.flatnonzero(ok & np.isin(di, list(idd)) & (di + h < e0))
        assert set(sid[f["ev"][grp[f["ev"]] == 0]]) == set(meta["sample_id"].to_numpy()[evr]), fold
        folds[fold] = f
    assert np.isin(y5[np.concatenate([f["ev"] for f in folds.values()])], [-1, 0, 1]).all()
    # bảng theo ngày × mã: lợi suất (đủ lưới), fnet5, volratio, có mặt
    Rp = np.full((T, N), np.nan)
    Rp[meta["date"].map(pos).to_numpy(), raw["ticker"].map(ix).to_numpy()] = d.loc[meta.index, "r"].to_numpy()
    gr = HX.ext_grid(U["ext"], d)
    gr = gr[gr["date"].isin(pos)]
    Rp[gr["date"].map(pos).to_numpy(), gr["ticker"].map(ix).to_numpy()] = gr["return"].clip(-0.2, 0.2).to_numpy()
    pres = np.zeros((T, N), bool)
    pres[di, ti] = True
    P = {}
    for k in (1, 5, 20):
        s = pd.DataFrame(Rp).rolling(k, min_periods=k).sum().to_numpy()
        P[f"ret{k}"] = s - np.nanmean(np.where(pres, s, np.nan), axis=1, keepdims=True)
    for c, nm in (("tech.fnet5", "fnet5"), ("tech.volratio", "volratio")):
        P[nm] = np.full((T, N), np.nan)
        P[nm][di, ti] = Xc[c].to_numpy()
    sec = pd.Series(Xc["sector"].astype(int).to_numpy()).groupby(ti).agg(lambda s: s.mode()[0]).reindex(range(N)).to_numpy()
    print("dựng xong dòng", len(sid), "| 48 mã", int((grp == 0).sum()), "| ngoài", int(grp.sum()), f"| {time.time() - t0:.0f}s", flush=True)
    # kề theo ngày cho mọi đồ thị
    ADJ = {g: [None] * T for g in GRAPHS}
    evs = {"G": ev} | {f"C1_{s}": K.rewire(ev, s) for s in range(3)}
    for i in range(T):
        t = str(pd.Timestamp(days[i]).date())
        on = np.flatnonzero(pres[i])
        for g, z in evs.items():
            pr = pairs_at(z, t)
            ADJ[g][i] = np.array([(ix[a], ix[b], w) for (a, b), w in pr.items()], float).reshape(-1, 3)
        real = ADJ["G"][i]
        k = int(sum(pres[i, int(a)] and pres[i, int(b)] for a, b, _ in real))
        same = [(a, b, 1.0) for x, a in enumerate(on) for b in on[x + 1:] if sec[a] == sec[b]]
        ADJ["C2"][i] = np.array(same, float).reshape(-1, 3)
        c = pd.DataFrame(Rp[max(0, i - 59):i + 1][:, on]).corr(min_periods=40).to_numpy()
        iu = np.triu_indices(len(on), 1)
        v = np.nan_to_num(c[iu], nan=-2)
        top = np.argsort(-v, kind="stable")[:k]
        ADJ["C3"][i] = np.c_[on[iu[0][top]], on[iu[1][top]], np.ones(len(top))].reshape(-1, 3)
        if i % 200 == 0:
            print("kề", i, "/", T, f"{time.time() - t0:.0f}s", flush=True)
    # cột hàng xóm: TB có trọng số qua hàng xóm có mặt ngày t
    NBF, HASNB = {}, {}
    for g in GRAPHS:
        A = {f"nb.{b}": np.full((T, N), np.nan) for b in NB}
        has = np.zeros((T, N), bool)
        for i in range(T):
            W = np.zeros((N, N))
            a_ = ADJ[g][i]
            if len(a_):
                a, b = a_[:, 0].astype(int), a_[:, 1].astype(int)
                W[a, b] = W[b, a] = a_[:, 2]
            W[:, ~pres[i]] = 0
            has[i] = W.sum(1) > 0
            for b in NB:
                v = P[b][i]
                ok = ~np.isnan(v)
                w = W[:, ok]
                s = w.sum(1)
                A[f"nb.{b}"][i] = np.where(s > 0, (w @ v[ok]) / np.where(s > 0, s, 1), np.nan)
        df = pd.DataFrame({c: a[di, ti] for c, a in A.items()})
        df["nb.gap5"] = P["ret5"][di, ti] - df["nb.ret5"]
        NBF[g], HASNB[g] = df.astype("float32"), has[di, ti]
    OUT.mkdir(parents=True, exist_ok=True)
    obj = dict(Xc=Xc, cols=cols, Lc=Lc, y5=y5, tick=tick, date=date, sid=sid, grp=grp, di=di, ti=ti, T=T, N=N, days=days, tk=tk,
               folds=folds, ADJ=ADJ, NBF=NBF, HASNB=HASNB, pres=pres)
    pickle.dump(obj, open(OUT / "prep.pkl", "wb"))
    cov = {f: {g: round(float(HASNB[g][folds[f]["ev"]].mean()), 3) for g in GRAPHS} for f in folds}
    cov48 = {f: round(float(HASNB["G"][folds[f]["ev"]][grp[folds[f]["ev"]] == 0].mean()), 3) for f in folds}
    covx = {f: round(float(HASNB["G"][folds[f]["ev"]][grp[folds[f]["ev"]] == 1].mean()), 3) for f in folds}
    print("tỷ lệ dòng chấm có ≥ 1 hàng xóm:", json.dumps(cov), "| G nhóm 48:", cov48, "| G nhóm ngoài:", covx, f"| {time.time() - t0:.0f}s", flush=True)


def day_rank(s, dd):
    return pd.Series(s).groupby(dd).rank(pct=True).to_numpy()


def save(name, fold, D, f, score):
    (OUT / "preds").mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"sample_id": D["sid"][f["ev"]], "score": score}).to_parquet(OUT / "preds" / f"{name}_{fold}.parquet", index=False)


def run_lgb(name):
    D = pickle.load(open(OUT / "prep.pkl", "rb"))
    X = D["Xc"] if name == "P" else pd.concat([D["Xc"], D["NBF"][name[3:]]], axis=1)
    for fold, f in D["folds"].items():
        t0, rk = time.time(), []
        for h in HS:
            y = np.searchsorted(R.B.CLASSES, np.where(D["Lc"][h] != -9, D["Lc"][h], -1))
            fi, ii = f[f"fit{h}"], f[f"inner{h}"]
            s = HX.fit_score(X.iloc[fi], y[fi], X.iloc[ii], y[ii], X.iloc[f["ev"]])
            rk.append(day_rank(s, D["date"][f["ev"]]))
        save(f"LGB_{name}", fold, D, f, np.mean(rk, 0))
        print(f"LGB_{name}", fold, f"{time.time() - t0:.0f}s", flush=True)


def run_gnn(name, seeds=(0, 1, 2)):
    import torch
    import torch.nn as nn
    import torch.nn.functional as Fn
    dev = "cuda"
    D = pickle.load(open(OUT / "prep.pkl", "rb"))
    T, N, di, ti = D["T"], D["N"], D["di"], D["ti"]
    num = [c for c in D["cols"] if c != "sector"]
    sec = D["Xc"]["sector"].astype(int).to_numpy()
    nsec = int(sec.max()) + 1

    class Net(nn.Module):
        def __init__(s, dim, hid=64, heads=2, fh=32):
            super().__init__()
            s.mlp = nn.Sequential(nn.Linear(dim, hid), nn.ReLU(), nn.Dropout(0.2), nn.Linear(hid, hid), nn.ReLU(), nn.Dropout(0.2))
            s.W = nn.Linear(hid, heads * fh, bias=False)
            s.a_s, s.a_d = nn.Parameter(torch.randn(heads, fh) * 0.1), nn.Parameter(torch.randn(heads, fh) * 0.1)
            s.out = nn.Linear(hid + heads * fh, 15)
            s.H, s.Fh = heads, fh

        def forward(s, x, A):                                       # x B,N,D; A B,N,N bool (có tự-nối)
            B_ = x.shape[0]
            h0 = s.mlp(x)
            h = s.W(h0).view(B_, N, s.H, s.Fh)
            e = Fn.leaky_relu((h * s.a_s).sum(-1).unsqueeze(2) + (h * s.a_d).sum(-1).unsqueeze(1), 0.2)   # B,i,j,H
            a = torch.softmax(e.masked_fill(~A.unsqueeze(-1), float("-inf")), dim=2).nan_to_num(0.0)
            h1 = Fn.elu(torch.einsum("bijh,bjhf->bihf", a, h).reshape(B_, N, -1))
            return s.out(torch.cat([h0, h1], -1)).view(B_, N, 5, 3)

    def adj(days_i):
        A = torch.zeros(len(days_i), N, N, dtype=torch.bool)
        A[:, torch.arange(N), torch.arange(N)] = True
        if name != "none":
            for k, i in enumerate(days_i):
                a_ = D["ADJ"][name][i]
                if len(a_):
                    a, b = torch.as_tensor(a_[:, 0].astype(int)), torch.as_tensor(a_[:, 1].astype(int))
                    A[k, a, b] = A[k, b, a] = True
        p = torch.as_tensor(D["pres"][days_i])
        return (A & p.unsqueeze(1) & p.unsqueeze(2)).to(dev)

    for fold, f in D["folds"].items():
        t0 = time.time()
        fit, inner = f["fit5"], f["inner5"]                         # purge 5 phiên cho mọi kỳ hạn (§49)
        mu = D["Xc"][num].iloc[fit].mean()
        sd = D["Xc"][num].iloc[fit].std().replace(0, 1).fillna(1)
        Z = ((D["Xc"][num] - mu) / sd).clip(-5, 5).fillna(0).to_numpy(np.float32)
        Z = np.c_[Z, np.eye(nsec, dtype=np.float32)[sec]]
        Xd = np.zeros((T, N, Z.shape[1]), np.float32)
        Xd[di, ti] = Z
        Xd = torch.as_tensor(Xd, device=dev)

        def labels(rows):
            Y = np.full((T, N, 5), -1, np.int64)
            for j, h in enumerate(HS):
                y = D["Lc"][h][rows]
                Y[di[rows], ti[rows], j] = np.where(y != -9, np.searchsorted(R.B.CLASSES, np.where(y != -9, y, -1)), -1)
            return torch.as_tensor(Y, device=dev)
        Yf, Yi = labels(fit), labels(inner)
        cw = [torch.as_tensor(len(fit) / (3 * np.bincount(np.searchsorted(R.B.CLASSES, D["Lc"][h][fit]), minlength=3)),
                              dtype=torch.float32, device=dev) for h in HS]
        fdays, idays, edays = np.unique(di[fit]), np.unique(di[inner]), np.unique(di[f["ev"]])
        Ai, Ae = adj(idays), adj(edays)

        def loss_fn(out, Y):
            return sum(Fn.cross_entropy(out[..., j, :].reshape(-1, 3), Y[..., j].reshape(-1), weight=cw[j], ignore_index=-1)
                       for j in range(5)) / 5
        Pe = 0
        for seed in seeds:
            torch.manual_seed(seed)
            rng = np.random.default_rng(seed)
            net = Net(Z.shape[1]).to(dev)
            opt = torch.optim.Adam(net.parameters(), lr=1e-3, weight_decay=1e-5)
            best, state, bad = np.inf, None, 0
            for ep in range(60):
                net.train()
                for b in np.array_split(rng.permutation(fdays), max(1, len(fdays) // 16)):
                    opt.zero_grad()
                    loss_fn(net(Xd[b], adj(b)), Yf[b]).backward()
                    opt.step()
                net.eval()
                with torch.no_grad():
                    li = float(loss_fn(net(Xd[idays], Ai), Yi[idays]))
                if li < best - 1e-5:
                    best, bad, state = li, 0, {k: v.clone() for k, v in net.state_dict().items()}
                else:
                    bad += 1
                    if bad >= 8:
                        break
            net.load_state_dict(state)
            net.eval()
            with torch.no_grad():
                Pe = Pe + torch.softmax(net(Xd[edays], Ae), -1).cpu().numpy() / len(seeds)   # E,N,5,3
            print(f"  GNN_{name} {fold} seed {seed}: dừng epoch {ep}, inner CE {best:.4f}", flush=True)
        loc = np.searchsorted(edays, di[f["ev"]])
        p = Pe[loc, ti[f["ev"]]]                                    # dòng chấm,5,3
        dd = D["date"][f["ev"]]
        save(f"GNN_{name}", fold, D, f, np.mean([day_rank(p[:, j, 2] - p[:, j, 1], dd) for j in range(5)], 0))
        print(f"GNN_{name}", fold, f"{time.time() - t0:.0f}s", flush=True)


def report():
    D = pickle.load(open(OUT / "prep.pkl", "rb"))
    names = ["LGB_P"] + [f"LGB_NB_{g}" for g in GRAPHS] + ["GNN_none"] + [f"GNN_{g}" for g in GRAPHS]
    rows, prow, desc = [], [], []
    S = {}
    for fold, f in D["folds"].items():
        y, dd, ev = D["y5"][f["ev"]], D["date"][f["ev"]], f["ev"]
        for n in names:
            p = pd.read_parquet(OUT / "preds" / f"{n}_{fold}.parquet")
            assert (p["sample_id"].to_numpy() == D["sid"][ev]).all()
            S[n, fold] = p["score"].to_numpy()
            rows.append({"model": n, "fold": fold, "AUC": R.auc_s(y, S[n, fold])})
            for lab, m in (("48", D["grp"][ev] == 0), ("ngoai", D["grp"][ev] == 1), ("co_nb", D["HASNB"]["G"][ev]), ("khong_nb", ~D["HASNB"]["G"][ev])):
                desc.append({"model": n, "fold": fold, "nhom": lab, "n": int(m.sum()), "AUC": R.auc_s(y[m], S[n, fold][m])})
        for x, a in (("GNN_G", "GNN_none"), ("LGB_NB_G", "LGB_P"), ("GNN_none", "LGB_P"), ("GNN_G", "LGB_P")):
            lo, hi = R.paired_boot(y, dd, S[x, fold], S[a, fold])
            prow.append({"x": x, "vs": a, "fold": fold, "d_auc": R.auc_s(y, S[x, fold]) - R.auc_s(y, S[a, fold]), "ci_lo": lo, "ci_hi": hi})
    t = pd.DataFrame(rows).pivot(index="model", columns="fold", values="AUC")[list(D["folds"])]
    t["mean"] = t.mean(1)
    p = pd.DataFrame(prow)
    pd.DataFrame(rows).to_csv(OUT / "auc.csv", index=False)
    p.to_csv(OUT / "paired.csv", index=False)
    pd.DataFrame(desc).to_csv(OUT / "desc.csv", index=False)
    print(t.round(4).to_string())
    print(p.round(4).to_string(index=False))
    for fam, x, base in (("GNN (luật chính)", "GNN", "GNN_none"), ("LightGBM (luật phụ)", "LGB_NB", "LGB_P")):
        d = t.loc[f"{x}_G", list(D["folds"])] - t.loc[base, list(D["folds"])]
        c1 = t.loc[[f"{x}_C1_{s}" for s in range(3)], "mean"].mean()
        ok = {"TB ≥ +0,005": d.mean() >= 0.005, "≥ 2/3 fold dương": (d > 0).sum() >= 2,
              "> C1": t.loc[f"{x}_G", "mean"] > c1, "> C2": t.loc[f"{x}_G", "mean"] > t.loc[f"{x}_C2", "mean"],
              "> C3": t.loc[f"{x}_G", "mean"] > t.loc[f"{x}_C3", "mean"]}
        print(f"{fam}: chênh TB {d.mean():+.4f}, từng fold {d.round(4).tolist()}, C1 TB {c1:.4f};", ok, "=>", "ĐẠT" if all(ok.values()) else "KHÔNG ĐẠT")
    dz = pd.DataFrame(desc).pivot_table(index=["nhom", "model"], columns="fold", values="AUC")
    print(dz.round(4).to_string())


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "prep":
        prep()
    elif cmd == "lgb":
        run_lgb(sys.argv[2])
    elif cmd == "gnn":
        run_gnn(sys.argv[2])
    elif cmd == "report":
        report()
