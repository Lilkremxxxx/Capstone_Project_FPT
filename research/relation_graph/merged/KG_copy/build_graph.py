"""Dựng đồ thị có ngày hiệu lực từ các bản trích (NHAT_KY §47b, §47d, §47e). Không đọc giá hay nhãn.

python KG/build_graph.py  ->  KG/data/edge_events.parquet (mỗi dòng một bằng chứng), KG/data/graph_report.json
active(ev, t): đồ thị tại phiên t, chỉ dùng bằng chứng valid_from <= t.
Đã tìm để dùng lại: validate_v2 (bộ kiểm + nhận mã), agree.key (chuẩn hoá tên ngoài sàn).
"""
import collections
import itertools
import json
import re

import pandas as pd

import validate_v2 as V
from agree import key
from build_article_entity import OUT, SRC

MONTHS, BRIDGE_MAX = 24, 6
SYM = {"own", "co", "coop", "deal", "legal", "credit", "compete", "trade", "other"}


def registry():
    lines = (OUT / "report_registry_raw.txt").read_text().splitlines()
    i = next(k for k, l in enumerate(lines) if l.startswith("report_id,"))
    r = pd.DataFrame([l.split(",") for l in lines[i + 1:] if l.startswith("REP_")], columns=lines[i].split(","))
    r["eff"] = r["effective_session"].where(r["effective_session"] != "", r["effective_session_estimated"])
    r = r[r.eff != ""]
    return r.groupby(["stock_id", r.fiscal_year.astype(int)]).eff.max().to_dict()  # bản muộn nhất (REVISION) là ngày an toàn


def load():
    rows = []
    for f in sorted((OUT / "rel/out").glob("*.json")):
        b, suf = f.name.split(".")[:2]
        if (b[:4], suf) not in (("news", "P"), ("bctn", "P")) and not (b[:2] in ("nr", "br", "bx") and suf == "S"):
            continue
        if V.check(b, suf)[2]:
            print("bỏ lô lỗi", b)
            continue
        for o in json.loads(f.read_text()):
            for r in o["rel"]:
                rows.append({"id": str(o["id"]), "batch": b, **{k: r[k] for k in ("a", "b", "type", "sign", "status", "mech")},
                             "ev": " | ".join(r["ev"])})
    return pd.DataFrame(rows)


def events():
    e = load()
    d = pd.read_parquet(SRC, columns=["article_id", "effective_trade_date"]).drop_duplicates("article_id")
    day = {str(i): str(t)[:10] for i, t in zip(d.article_id, d.effective_trade_date)}
    reg = registry()

    def when(i):
        if re.match(r"^[A-Z0-9]{3}_\d{4}_\d+$", i):
            a, y, _ = i.split("_")
            return reg.get((a, int(y)))
        return day.get(i)
    e["valid_from"] = e.id.map(when)
    e["src"] = e.id.str.contains("_").map({True: "bctn", False: "news"})
    lost = e.valid_from.isna() | e.valid_from.isin(["None", "nan", "NaT"])
    U = set(V.U)
    e["in_u"] = e.a.isin(U).astype(int) + e.b.isin(U).astype(int)
    # §47d.1 bỏ cụm coop/co giữa các mã không phải mã chính của bài
    m = pd.read_parquet(OUT / "article_entity.parquet", columns=["article_id", "ticker", "is_assigned", "in_title"])
    main = m[m.is_assigned | m.in_title].assign(i=lambda x: x.article_id.astype(str)).groupby("i").ticker.agg(set).to_dict()
    side = e.type.isin(["coop", "co"]) & (e.in_u == 2) & (e.src == "news") & [not ({a, b} & main.get(i, set())) for i, a, b in zip(e.id, e.a, e.b)]
    n = e[side].groupby(["id", "type"]).size()
    clique = side & [n.get((i, t), 0) >= 3 for i, t in zip(e.id, e.type)]
    rep = {"relations_raw": len(e), "no_date": int(lost.sum()), "clique_dropped": int(clique.sum()), "planned": int((e.status == "planned").sum())}
    e = e[~lost & ~clique & (e.status != "planned")].copy()
    ka_list = []
    for x in e.a:
        if x in U:
            ka_list.append(x)
        else:
            ka_list.append(key(x, None))
    e["ka"] = ka_list
    kb_list = []
    for x in e.b:
        if x in U:
            kb_list.append(x)
        else:
            kb_list.append(key(x, None))
    e["kb"] = kb_list
    e = e[e.ka != e.kb]
    e["x"], e["y"] = [min(p) for p in zip(e.ka, e.kb)], [max(p) for p in zip(e.ka, e.kb)]
    rep |= {"events": len(e), "by_src": e.src.value_counts().to_dict(), "by_type_48": e[e.in_u == 2].type.value_counts().to_dict(),
            "pairs_48": int(e[e.in_u == 2][["x", "y"]].drop_duplicates().shape[0])}
    return e, rep


def active(ev, t):
    """Cạnh còn hiệu lực ở phiên t: bằng chứng mới nhất <= t là existing/new và không quá 24 tháng (§47d.4)."""
    lo = (pd.Timestamp(t) - pd.DateOffset(months=MONTHS)).strftime("%Y-%m-%d")
    z = ev[ev.valid_from <= t].sort_values(["valid_from", "id"])
    z = z.groupby(["x", "y", "type"], sort=False).tail(1)
    return z[(z.status != "ended") & (z.valid_from >= lo)]


def edges48(ev, t, bridge=True):
    """Cạnh mã-mã tại t: {(A, B): [(kiểu, dấu, trọng số)]}; cầu nối own/co qua chủ chung (<= 6 mã) trọng số 0,5."""
    z = active(ev, t)
    g = collections.defaultdict(list)
    for r in z[z.in_u == 2].itertuples():
        g[(r.x, r.y)].append((r.type, r.sign, 1.0))
    if bridge:
        w = z[(z.in_u == 1) & z.type.isin(["own", "co"])]
        nb = collections.defaultdict(set)
        for r in w.itertuples():
            t48, ext = (r.x, r.y) if r.x in set(V.U) else (r.y, r.x)
            nb[ext].add(t48)
        for s in nb.values():
            if 2 <= len(s) <= BRIDGE_MAX:
                for p in itertools.combinations(sorted(s), 2):
                    g[p].append(("co", "+", 0.5))
    return g


if __name__ == "__main__":
    e, rep = events()
    e.to_parquet(OUT / "edge_events.parquet", index=False)
    for t in ("2021-06-30", "2022-06-30", "2023-06-30", "2024-06-30", "2025-06-30"):
        g, g0 = edges48(e, t), edges48(e, t, bridge=False)
        rep[f"edges@{t}"] = {"pairs": len(g), "no_bridge": len(g0), "nodes": len({n for p in g for n in p}),
                             "types": dict(collections.Counter(x[0] for v in g0.values() for x in v))}
        # PIT: cắt dữ liệu sau t rồi dựng lại phải y hệt
        assert edges48(e[e.valid_from <= t], t) == g, t
    (OUT / "graph_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    print(json.dumps(rep, indent=1, ensure_ascii=False))
