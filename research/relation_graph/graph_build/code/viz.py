"""Interactive HTML views (pyvis / vis-network, JS embedded inline so the files open offline)."""
import html

import pandas as pd
from pyvis.network import Network

from common import OUT
from graph import load, snapshot

NODE_COLOR = {"group": "#d62728", "listed_company": "#1f77b4", "unlisted_company": "#9edae5", "person": "#c49c94",
              "project_theme": "#ff7f0e", "sector": "#2ca02c", "commodity_macro": "#9467bd"}
EDGE_COLOR = {"bctc_notes": "#d62728", "bctc_related_party": "#e377c2", "ohlcv_excess_corr": "#1f77b4",
              "macro_beta": "#9467bd", "macro_beta_gold_yahoo_NEW": "#bcbd22", "news_comention": "#7f7f7f",
              "news_keyword": "#ff7f0e", "stock_universe": "#2ca02c", "vietcap_profile_snapshot": "#8c564b",
              "wikidata_snapshot": "#17becf"}
VIN_KEYS = ("vinfast", "vinpearl", "vinspeed", "vinmec", "vinschool", "vincom", "sado", "sdi", "vinhomes", "vinwonders",
            "vinbrain", "vines", "vinenergo", "vinmetal", "vin3s")
LATEST = "2026-11-30"


def _fmt(v):
    return "" if pd.isna(v) else f"{v:g}"


def render(nodes, e, path, heading, root=None):
    net = Network(height="820px", width="100%", directed=True, cdn_resources="in_line", bgcolor="#ffffff")
    nd = nodes.set_index("id")
    keep = set(e.src) | set(e.dst)
    for i in keep:
        n = nd.loc[i]
        net.add_node(i, label=(n.ticker if isinstance(n.ticker, str) else str(n["name"]))[:28], color=NODE_COLOR[n.type],
                     title=f"{n['name']}\nid: {i}\ntype: {n.type}\naliases: {n.aliases}",
                     size=30 if i == root else (18 if n.in_universe else 10), shape="dot")
    # one drawn edge per (src, dst, rel, source): the snapshot already holds at most one live row per pair
    for r in e.itertuples():
        vt = "" if pd.isna(r.valid_to) else r.valid_to.date()
        tip = (f"{r.rel_type}  value={_fmt(r.value)}\nsource: {r.source} ({r.confidence}, pit_safe={r.pit_safe})\n"
               f"valid: {r.valid_from.date()} -> {vt}\nevidence: {r.evidence[:300]}")
        net.add_edge(r.src, r.dst, title=tip, color=EDGE_COLOR.get(r.source, "#999999"),
                     dashes=bool(r.confidence == "hypothesis" or not r.pit_safe),
                     width=2.5 if r.rel_type in ("subsidiary_of", "associate_of") else 1,
                     arrows="to" if r.rel_type not in ("co_moves_with", "co_mentioned_with", "same_sector") else "")
    net.barnes_hut(gravity=-6000, spring_length=140)
    out = net.generate_html()
    legend = "".join(f'<span style="color:{c}">&#9679; {k}</span> ' for k, c in NODE_COLOR.items())
    legend += "<br>" + "".join(f'<span style="color:{c}">&#9472;&#9472; {k}</span> ' for k, c in EDGE_COLOR.items())
    head = (f'<div style="font:14px sans-serif;padding:8px 12px"><b>{html.escape(heading)}</b><br>'
            f'<span style="font-size:12px">{legend}<br>dashed = hypothesis or snapshot-only (not point-in-time). '
            f'Hover an edge for rel_type, value, source, evidence, valid_from.</span></div>')
    out = out.replace("<body>", "<body>" + head, 1)
    path.write_text(out, encoding="utf-8")
    return len(keep), len(e)


def vin_ego(nodes, e_all, date, include_snapshot_only):
    e = snapshot(date, e_all, include_snapshot_only)
    nt = nodes.set_index("id").type
    hop1 = set(e[e.src.eq("VIC")].dst) | set(e[e.dst.eq("VIC")].src)
    big = {"listed_company", "group", "project_theme", "sector", "commodity_macro"}
    # display pruning: VIC lists ~100 subsidiaries; keep in-universe/theme/macro nodes, Vin-branded unlisted firms
    # and the 12 largest-% unlisted holdings. edges.parquet keeps everything.
    e1 = e[(e.src.eq("VIC") | e.dst.eq("VIC"))]
    unl = e1[e1.rel_type.isin(["subsidiary_of", "associate_of", "invests_in", "major_shareholder_of"])]
    unl = unl.assign(other=unl.src.where(unl.dst.eq("VIC"), unl.dst))
    unl = unl[unl.other.map(nt).isin(["unlisted_company", "person"])]
    top = set(unl.sort_values("value", ascending=False).other.head(12))
    vin = {i for i in hop1 if nt.get(i) in ("unlisted_company", "person") and any(k in i for k in VIN_KEYS)}
    keep1 = {"VIC"} | {i for i in hop1 if nt.get(i) in big} | top | set(sorted(vin)[:25])
    hop2 = set()
    for i in keep1 - {"VIC"}:
        if nt.get(i) in ("listed_company", "group", "project_theme"):
            nb = set(e[e.src.eq(i)].dst) | set(e[e.dst.eq(i)].src)
            hop2 |= {j for j in nb if nt.get(j) in big}
    keep = keep1 | hop2
    sub = e[e.src.isin(keep) & e.dst.isin(keep)]
    # hop-2 macro/sector/co-move edges between non-root nodes make a hairball: keep those only around VIC's peers
    sub = sub[~(sub.rel_type.isin(["sensitive_to", "in_sector"]) & ~sub.src.isin({"VIC", "VHM", "VRE"}))]
    return sub


def main():
    nodes, e = load()
    res = {}
    for date, fname, snap_only in (("2023-06-30", "vin_ego_2023-06-30.html", False),
                                   (LATEST, "vin_ego_latest.html", True)):
        sub = vin_ego(nodes, e, date, snap_only)
        res[fname] = render(nodes, sub, OUT / fname,
                            f"Vingroup ego-graph (2 hops, pruned for display) at {date}"
                            + (" + snapshot-only edges (dashed)" if snap_only else " - point-in-time edges only"),
                            root="VIC")
    s = snapshot(LATEST, e)
    tick = set(nodes[nodes.in_universe].id) | set(nodes[nodes.type == "sector"].id)
    s = s[s.src.isin(tick) & s.dst.isin(tick)
          & s.rel_type.isin(["in_sector", "subsidiary_of", "associate_of", "co_moves_with", "major_shareholder_of",
                             "related_party_txn"])]
    res["all48_latest.html"] = render(nodes, s, OUT / "all48_latest.html",
                                      f"48 tickers at {LATEST}: sector + ownership between tickers + co-movement "
                                      "(point-in-time edges only)")
    for k, (n, m) in res.items():
        print(f"{k}: {n} nodes, {m} edges")
    return res


if __name__ == "__main__":
    main()
