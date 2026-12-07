"""End-to-end build: python code/build_graph.py  (run with graph_build/.venv python).

Writes out/nodes.{parquet,csv}, out/edges.{parquet,csv}, out/build_stats.json, the HTML views, then runs selfcheck.
HTTP responses (Vietcap, Wikidata, Yahoo gold) are cached in raw/, so reruns are offline.
"""
import itertools
import json

import sys

import pandas as pd

import src_bctc
import src_market
import src_news
import src_snapshot
from common import EDGE_COLS, NODE_COLS, OUT, SECTORS, TICKERS, edges_frame

MACRO_NAMES = {"macro:brent": "Dầu Brent", "macro:dxy": "Chỉ số USD (DXY)", "macro:sp500": "S&P 500",
               "macro:vnindex": "VN-Index", "macro:gold": "Vàng (GC=F, nguồn mới)"}
SECTOR_START = pd.Timestamp("2020-01-01")       # Stock_universe.json is a fixed design choice for the whole sample


def sector_rows():
    rows = []
    for key, (name, syms) in SECTORS.items():
        for t in syms:
            rows.append(dict(src=t, dst=f"sector:{key}", rel_type="in_sector", source="stock_universe",
                             evidence="Stock_universe.json categories", valid_from=SECTOR_START, valid_to=pd.NaT,
                             value=None, confidence="verified", pit_safe=True))
        for a, b in itertools.combinations(sorted(syms), 2):
            rows.append(dict(src=a, dst=b, rel_type="same_sector", source="stock_universe",
                             evidence=f"Stock_universe.json: {name}", valid_from=SECTOR_START, valid_to=pd.NaT,
                             value=None, confidence="verified", pit_safe=True))
    return rows


def confirm_themes(e):
    """A news theme edge (ticker -> theme:vinX) becomes 'extracted' when the ticker's own statements, already published
    by that snapshot, list an entity carrying the theme's name (subsidiary / associate / investment)."""
    bctc = e[(e.source == "bctc_notes") & e.pit_safe]
    m = (e.rel_type == "mentions_theme") & e.dst.str.startswith("theme:vin")
    for i in e.index[m]:
        t, key, vf = e.at[i, "src"], e.at[i, "dst"].split(":")[1], e.at[i, "valid_from"]
        hit = bctc[(bctc.dst.eq(t) | bctc.src.eq(t)) & (bctc.src.str.contains(key) | bctc.dst.str.contains(key))
                   & (bctc.valid_from <= vf) & (bctc.valid_to.isna() | (vf < bctc.valid_to))]
        if len(hit):
            h = hit.iloc[0]
            e.at[i, "confidence"] = "extracted"
            e.at[i, "evidence"] += f" | confirmed by statements: {h.src} {h.rel_type} {h.dst} ({h.evidence[:60]})"
    return e


def node_table(e, bctc_names, snap_names):
    ids = pd.unique(pd.concat([e.src, e.dst]))
    theme_names = {k: v[0] for k, v in src_news.THEMES.items()}
    subs = e[(e.rel_type == "subsidiary_of") & (e.source == "bctc_notes")].groupby("dst").src.nunique()
    rows = []
    for i in ids:
        if i in TICKERS:
            typ = "group" if subs.get(i, 0) >= 10 else "listed_company"
            name, aliases = src_news.BRAND[i].split("|")[0], [i] + src_news.BRAND[i].split("|")
        elif i.startswith("sector:"):
            typ, name, aliases = "sector", SECTORS[i[7:]][0], []
        elif i.startswith("macro:"):
            typ, name, aliases = "commodity_macro", MACRO_NAMES[i], []
        elif i.startswith(("theme:", "project:")):
            typ, name, aliases = "project_theme", theme_names[i], []
        elif i.startswith("person:"):
            typ, name, aliases = "person", snap_names.get(i, i[7:]), []
        else:
            typ = "unlisted_company"     # shortcut: listed-but-outside-48 firms (VPL, VFS) are not told apart
            name, aliases = bctc_names.get(i, (snap_names.get(i, i), []))
        rows.append(dict(id=i, name=name, type=typ, ticker=i if i in TICKERS else None, in_universe=i in TICKERS,
                         aliases="; ".join(dict.fromkeys(aliases))))
    return pd.DataFrame(rows, columns=NODE_COLS)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    stats = {}
    print("[1/5] statements notes ...", flush=True)
    obs, recall, fil = src_bctc.collect()
    b = src_bctc.to_edges(obs, fil, recall)
    recall.to_csv(OUT / "bctc_recall.csv", index=False)
    r = recall.dropna(subset=["n_subs_stated"])
    stats["bctc"] = dict(files=len(recall), observations=len(obs), obs_by_class=obs.cls.value_counts().to_dict(),
                         ocr_row_shift_repairs=int(obs.get("shifted").eq(True).sum()),
                         recall_filings_with_stated_count=len(r),
                         recall_parsed_over_stated=round(float(r.n_subs_parsed.clip(upper=r.n_subs_stated).sum()
                                                               / r.n_subs_stated.sum()), 3))
    print("[2/5] co-movement + macro betas ...", flush=True)
    m_rows, snaps, gold_note = src_market.build()
    stats["market"] = dict(snapshots=len(snaps), first=str(snaps[0].date()), last=str(snaps[-1].date()), gold=gold_note)
    print("[3/5] news ...", flush=True)
    n_rows, stats["news"] = src_news.build(snaps)
    print("[4/5] snapshot-only sources ...", flush=True)
    s_rows, stats["snapshot_sources"] = src_snapshot.build()
    snap_names = {}
    for x in s_rows:
        snap_names[x["src"]] = x.pop("_name") or x["src"]
    print("[5/5] assemble ...", flush=True)
    e = pd.concat([b, edges_frame(m_rows), edges_frame(n_rows), edges_frame(s_rows), edges_frame(sector_rows())],
                  ignore_index=True)[EDGE_COLS]
    e = e[e.src.notna() & e.dst.notna() & (e.src != e.dst)].reset_index(drop=True)
    e["value"] = pd.to_numeric(e.value, errors="coerce")
    e = confirm_themes(e)
    nodes = node_table(e, src_bctc.names(obs), snap_names)
    e.to_parquet(OUT / "edges.parquet", index=False)
    e.to_csv(OUT / "edges.csv", index=False, encoding="utf-8-sig")
    nodes.to_parquet(OUT / "nodes.parquet", index=False)
    nodes.to_csv(OUT / "nodes.csv", index=False, encoding="utf-8-sig")
    stats["counts_by_source_rel"] = {f"{s} | {r}": int(n) for (s, r), n in e.groupby(["source", "rel_type"]).size().items()}
    stats["counts_by_confidence"] = e.confidence.value_counts().to_dict()
    stats["pit_safe"] = e.pit_safe.value_counts().rename(str).to_dict()
    stats["nodes_by_type"] = nodes.type.value_counts().to_dict()
    (OUT / "build_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=2, default=str))
    import viz
    viz.main()
    import selfcheck  # noqa: F401  (runs the asserts on the fresh build)


if __name__ == "__main__":
    main()
