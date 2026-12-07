"""Task 5: bảng cặp mã 48 x 48 tại ngày t: cạnh trực tiếp + đường 2 bước A - X - B qua thực thể ngoài 48 mã.

Luật: dùng build_graph.active() của Nam cho từng bước, nên một đường chỉ có khi CẢ HAI bước còn hiệu lực ở t
(phần giao của hai khoảng ngày). Bỏ bước loại `input` (hàng hoá như dầu). X nối > 6 mã bị gắn cờ hub (ngưỡng cầu nối của Nam).
python merged/code/pair_paths.py [YYYY-MM-DD ...]   (mặc định 2026-12-02 = ngày đóng băng, và 2023-06-30)
-> merged/pair_paths_<t>.parquet/.csv (mỗi cặp một dòng), merged/pair_paths_long_<t>.parquet (mỗi đường một dòng),
   merged/VIC_duong_di.md
"""
import collections
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
M = HERE.parent
sys.path.insert(0, str(M / "KG_copy"))
import build_graph as G  # noqa: E402
import validate_v2 as V  # noqa: E402

U = set(V.U)
HUB = G.BRIDGE_MAX
EV = pd.read_parquet(M / "KG_copy/data/frozen_merged_2026-12-02/edge_events.parquet")


def runs(ev, t):
    """Cho mỗi (x, y, type) còn hiệu lực ở t: số bằng chứng, nguồn, ngày đầu của chuỗi hiện tại (sau dòng ended gần nhất), mech mới nhất."""
    z = G.active(ev, t)
    lo = (pd.Timestamp(t) - pd.DateOffset(months=G.MONTHS)).strftime("%Y-%m-%d")
    e = ev[ev.valid_from <= t].sort_values(["valid_from", "id"])
    last_end = e[e.status == "ended"].groupby(["x", "y", "type"]).valid_from.max()
    out = []
    for r in z.itertuples():
        g = e[(e.x == r.x) & (e.y == r.y) & (e.type == r.type) & (e.status != "ended")]
        le = last_end.get((r.x, r.y, r.type))
        if le is not None:
            g = g[g.valid_from > le]
        w = g[g.valid_from >= lo]
        mech, evp = r.mech, r.ev
        bn = w[w.src == "bctc_notes"]
        if r.type == "own" and len(bn):  # own: ưu tiên dòng % của thuyết minh BCTC (rõ lý do nhất)
            mech, evp = bn.iloc[-1].mech, bn.iloc[-1].ev
        out.append({"x": r.x, "y": r.y, "type": r.type, "in_u": r.in_u, "n_ev": len(w), "srcs": ",".join(sorted(set(w.src))),
                    "since": g.valid_from.min(), "last": r.valid_from, "mech": mech, "ev": evp,
                    "ext_name": r.b if r.a in U else r.a})
    return pd.DataFrame(out)


def table(t):
    R = runs(EV, t)
    d = R[R.in_u == 2]
    h = R[(R.in_u == 1) & (R.type != "input")].copy()
    t_list = []
    for x, y in zip(h.x, h.y):
        if x in U:
            t_list.append(x)
        else:
            t_list.append(y)
    h["T"] = t_list
    x_list = []
    for x, y in zip(h.x, h.y):
        if x in U:
            x_list.append(y)
        else:
            x_list.append(x)
    h["X"] = x_list
    deg = h.groupby("X").T.nunique()
    paths = []
    for X, g in h.groupby("X"):
        for a, b in ((a, b) for a in g.itertuples() for b in g.itertuples() if a.T < b.T):
            paths.append({"date": t, "A": a.T, "B": b.T, "X_key": X, "X_name": b.ext_name, "hop_A": f"{a.type}: {a.mech}", "hop_B": f"{b.type}: {b.mech}",
                          "src_A": a.srcs, "src_B": b.srcs, "since": max(a.since, b.since), "ev_A": a.ev, "ev_B": b.ev,
                          "x_degree": int(deg[X]), "hub": bool(deg[X] > HUB)})
    P = pd.DataFrame(paths)
    pairs = set(zip(d.x, d.y)) | (set(zip(P.A, P.B)) if len(P) else set())
    rows = []
    for a, b in sorted(pairs):
        q = d[(d.x == a) & (d.y == b)]
        p = P[(P.A == a) & (P.B == b)] if len(P) else P
        pn = p[~p.hub] if len(p) else p
        if len(pn):
            via_parts = []
            for r in pn.sort_values("since").head(5).itertuples():
                via_parts.append(f"{r.X_name} ({r.hop_A.split(':')[0]}/{r.hop_B.split(':')[0]}, từ {r.since})")
            via = " | ".join(via_parts)
        else:
            via = ""
        if len(pn):
            path_srcs = set()
            for c in ("src_A", "src_B"):
                for x in pn[c]:
                    for s in x.split(","):
                        if s:
                            path_srcs.add(s)
            path_sources = ",".join(sorted(path_srcs))
        else:
            path_sources = ""
        rows.append({"date": t, "A": a, "B": b,
                     "direct_types": ",".join(sorted(q.type)), "direct_n_evidence": int(q.n_ev.sum()),
                     "direct_sources": ",".join(sorted({s for x in q.srcs for s in x.split(",") if s})),
                     "direct_since": q.since.min() if len(q) else None,
                     "direct_detail": " | ".join(f"{r.type}: {r.mech[:70]} [{r.ev[:40]}]" for r in q.sort_values("type", key=lambda c: c != "own").itertuples()),
                     "n_paths_2hop": len(pn), "n_paths_2hop_via_hub": int(len(p) - len(pn)),
                     "via": via,
                     "path_sources": path_sources,
                     "path_since": pn.since.min() if len(pn) else None})
    T = pd.DataFrame(rows)
    T.to_parquet(M / f"pair_paths_{t}.parquet", index=False)
    T.to_csv(M / f"pair_paths_{t}.csv", index=False, encoding="utf-8-sig")
    if len(P):
        P.to_parquet(M / f"pair_paths_long_{t}.parquet", index=False)
    only2 = T[(T.direct_types == "") & (T.n_paths_2hop > 0)]
    print(t, "cặp:", len(T), "| có cạnh trực tiếp:", int((T.direct_types != "").sum()), "| chỉ có đường 2 bước (không hub):", len(only2),
          "| đường 2 bước:", len(P), "(hub:", int(P.hub.sum()) if len(P) else 0, ")")
    if len(only2):
        print(only2[["A", "B", "via"]].to_string())
    return T, P


def vic_md(res):
    L = ["# VIC nối tới những mã nào (đồ thị gộp Nam + BCTC)", "",
         "Đồ thị: `KG_copy/data/frozen_merged_2026-12-02/edge_events.parquet`. Luật hiệu lực của Nam: bằng chứng mới nhất <= ngày xem,",
         "chưa `ended`, không cũ hơn 24 tháng. Đường 2 bước A–X–B chỉ tính khi **cả hai bước** còn hiệu lực ở ngày xem.",
         "Nguồn: `news`/`bctn` = Nam (LLM đọc tin / báo cáo thường niên); `bctc_notes`/`bctc_rpt` = tôi (code đọc bảng thuyết minh BCTC / bảng bên liên quan).",
         "\"Số bằng chứng\" = số dòng bằng chứng của các loại cạnh đang hiệu lực trong 24 tháng trước ngày xem.", ""]
    for t, (T, P) in res.items():
        v = T[(T.A == "VIC") | (T.B == "VIC")].copy()
        ma_list = []
        for a, b in zip(v.A, v.B):
            if a == "VIC":
                ma_list.append(b)
            else:
                ma_list.append(a)
        v["Mã"] = ma_list
        L += [f"## Ngày xem {t}", "", f"VIC nối tới **{len(v)} mã**: {', '.join(sorted(v['Mã']))}.", "",
              "| Mã | Cạnh trực tiếp (loại) | Số bằng chứng | Nguồn | Từ ngày | Chi tiết (bằng chứng mới nhất) | Đường 2 bước (không hub) | Qua thực thể (5 đầu) |",
              "|---|---|---:|---|---|---|---:|---|"]
        for r in v.sort_values(["direct_n_evidence"], ascending=False).itertuples():
            det = r.direct_detail.replace("|", "/")[:450]
            L.append(f"| {r.Mã} | {r.direct_types or '–'} | {r.direct_n_evidence} | {r.direct_sources or r.path_sources} | "
                     f"{r.direct_since or r.path_since} | {det or '–'} | {r.n_paths_2hop} | {(r.via or '–').replace('|', ';')[:300]} |")
        L.append("")
    (M / "VIC_duong_di.md").write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    ds = sys.argv[1:] or ["2026-12-02", "2023-06-30"]
    vic_md({t: table(t) for t in ds})
