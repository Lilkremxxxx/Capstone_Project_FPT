"""Đồ thị cho tập mã mở rộng U = 48 mã + 83 mã ngoài của §40 (NHAT_KY_LAPTOP.md §49). Không đọc giá hay nhãn.

python KG/ext_graph.py  ->  KG/data/ext_graph/{edge_events_U.parquet, U.json, SHA256.txt, report.json}
(i) bản trích đóng băng của mình: tên ngoài 48 mã gán sang mã niêm yết khi tên chuẩn hoá khớp đúng một mã;
(ii) VCKG gán mã toàn sàn như vckg_coverage. Cạnh tại t: build_graph.edges48 với V.U = U.
Đã tìm để dùng lại: vckg_merge (norm, TYPE, EXTRA, url_day, key_url, ticker_map), vckg_coverage (gán toàn sàn), build_graph.edges48.
"""
import hashlib
import json
import sys

import pandas as pd

sys.path.insert(0, ".")
import build_graph as G  # noqa: E402
import vckg_merge as M  # noqa: E402
from build_article_entity import OUT, SRC  # noqa: E402

DST = OUT / "ext_graph"
EXT = OUT.parent.parent / "New_method_training/Seperate_task/data/ext_hose"


def universe():
    e = pd.read_parquet(EXT / "ext_tokens.parquet", columns=["ticker", "liquid", "head1_mask"])
    ext = sorted(e[e.liquid & (e.head1_mask == 1)].ticker.unique())
    base = json.loads((EXT / "base48.json").read_text())
    return sorted(set(base) | set(ext)), sorted(base), ext


def listing_map():
    L = [x for x in json.load(open(OUT / "vckg/listing/symbols_all.json")) if x["type"] == "STOCK" and x["board"] in ("HSX", "HNX")]
    m = {}
    for x in L:
        for k in (x["organName"], x["organShortName"], x["symbol"], "ctcp " + (x["organShortName"] or "")):
            if k and M.norm(k) not in ("", "ctcp"):
                m.setdefault(M.norm(k), set()).add(x["symbol"])
    m = {k: v.pop() for k, v in m.items() if len(v) == 1}
    return m | M.EXTRA


def events(U):
    m = listing_map()
    f = pd.read_parquet(M.FROZEN)
    n_map = 0
    for c, k in (("a", "ka"), ("b", "kb")):
        hit = f[c].map(lambda x: m.get(M.norm(x)))
        sw = hit.notna() & ~f[c].isin(G.V.U)            # tên ngoài 48 mã khớp một mã niêm yết
        n_map += int(sw.sum())
        f.loc[sw, k] = hit[sw]
    f = f[f.ka != f.kb].copy()
    nodes = pd.read_csv(M.V / "nodes.csv", encoding="utf-8-sig")
    tk = M.ticker_map(nodes)                             # 48 mã theo bí danh (như vckg_merge)
    for i, nm in zip(nodes.node_id, nodes.name):         # còn lại: toàn sàn theo tên (như vckg_coverage)
        if i not in tk and (t := m.get(M.norm(nm))):
            tk[i] = t
    d = pd.read_parquet(SRC, columns=["url", "effective_trade_date"]).dropna()
    ours = {M.key_url(u): str(t)[:10] for u, t in zip(d.url, d.effective_trade_date)}
    e = pd.read_csv(M.V / "edges.csv", encoding="utf-8-sig")
    e = e[e.predicate.isin(M.TYPE) & (e.factual_status == "FACT")]
    rows = []
    for r in e.itertuples():
        a, b = tk.get(r.subject_id, "vckg:" + r.subject_id), tk.get(r.object_id, "vckg:" + r.object_id)
        if a == b:
            continue
        for j, u in enumerate(str(r.source_urls).split()):
            rows.append({"id": f"{r.edge_uid}#{j}", "batch": "vckg", "a": a, "b": b, "type": M.TYPE[r.predicate], "sign": "+",
                         "status": "existing", "mech": r.predicate, "ev": u, "valid_from": M.url_day(u, ours), "src": "vckg", "ka": a, "kb": b})
    v = pd.DataFrame(rows)
    v = v[v.valid_from.notna()]
    z = pd.concat([f, v], ignore_index=True)
    Us = set(U)
    z["in_u"] = z.ka.isin(Us).astype(int) + z.kb.isin(Us).astype(int)
    z["x"], z["y"] = [min(p) for p in zip(z.ka, z.kb)], [max(p) for p in zip(z.ka, z.kb)]
    return z[f.columns.tolist()], {"own_names_mapped_to_listing": n_map, "vckg_rows": len(v)}


def main():
    U, base, ext = universe()
    z, rep = events(U)
    G.V.U = U
    rep |= {"U": len(U), "base": len(base), "ext": len(ext), "events": len(z), "events_in_u2": int((z.in_u == 2).sum())}
    for t in ("2021-06-30", "2022-06-30", "2023-06-30", "2024-06-30", "2025-06-30"):
        g = G.edges48(z, t)
        assert G.edges48(z[z.valid_from <= t], t) == g, t       # PIT
        nd = {n for p in g for n in p}
        rep[f"@{t}"] = {"pairs": len(g), "pairs_direct": len(G.edges48(z, t, bridge=False)), "nodes": len(nd),
                        "ext_nodes": len(nd & set(ext)), "ext_ext_pairs": sum(a in ext and b in ext for a, b in g)}
    DST.mkdir(exist_ok=True)
    z.to_parquet(DST / "edge_events_U.parquet", index=False)
    (DST / "U.json").write_text(json.dumps({"U": U, "base": base, "ext": ext}))
    h = hashlib.sha256((DST / "edge_events_U.parquet").read_bytes()).hexdigest()
    (DST / "SHA256.txt").write_text(f"{h}  edge_events_U.parquet\n")
    (DST / "report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    print(json.dumps(rep, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
