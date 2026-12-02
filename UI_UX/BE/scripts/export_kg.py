# ruff: noqa: B905, E501  -- offline script: zips run over columns of one frame; usage lines stay whole
"""Export the frozen relation graph (Nam's KG + BCTC notes, merged 02/12/2026) for the console's "Đồ thị quan hệ" view.

Offline only (pandas + networkx, not BE dependencies). Based on Nam's KG/viz/export_graph.py; the validity rule is
Nam's KG/build_graph.active(): an edge (x, y, type) is on at day t when its latest evidence <= t is not `ended` and is
not older than 24 months (pandas DateOffset, end-of-month clamped). Here that rule is turned into closed-open date
intervals per edge, so the browser only checks start <= t < end; the script proves the intervals equal active() on
every date where the answer can change.

    python export_kg.py --frozen .../frozen_merged_2026-12-02/edge_events.parquet --news .../full_canonical_news_v2_4.parquet \
        --universe .../Stock_universe.json --out <dir> [--live kg_live_events.parquet] [--nam <Nam frozen parquet> --fixture <json>]

Writes <out>/kg_graph.json and <out>/kg_evidence.json (UI_UX/BE/data/kg on the minipc; app/modules/data/kg.py serves them). Evidence never carries the verbatim `ev` quote of
news / annual-report rows (T-059: news content is not redistributed): news = link + title + mechanism, annual report =
report + page, BCTC = period + file/page pointer + mechanism (holds the %).
"""

from __future__ import annotations

import argparse
import collections
import gzip
import hashlib
import itertools
import json
import re
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

MONTHS, BRIDGE_MAX = 24, 6
COLS = [
    "id",
    "batch",
    "a",
    "b",
    "type",
    "sign",
    "status",
    "mech",
    "ev",
    "valid_from",
    "src",
    "in_u",
    "ka",
    "kb",
    "x",
    "y",
]
NAM_SRC = {"news", "bctn"}
BCTC_SRC = {"bctc_notes", "bctc_rpt"}
PARITY_DATES = ["2021-06-30", "2022-06-30", "2023-06-30", "2024-06-30", "2025-06-30"]
PATH_DATES = ["2023-06-30", "2026-12-02"]


# ---------------------------------------------------------------- Nam's rule, verbatim (reference for the checks)
def active(ev: pd.DataFrame, t: str) -> pd.DataFrame:
    lo = (pd.Timestamp(t) - pd.DateOffset(months=MONTHS)).strftime("%Y-%m-%d")
    z = ev[ev.valid_from <= t].sort_values(["valid_from", "id"])
    z = z.groupby(["x", "y", "type"], sort=False).tail(1)
    return z[(z.status != "ended") & (z.valid_from >= lo)]


def edges48(ev: pd.DataFrame, t: str, U: set[str], bridge: bool = True) -> set[tuple[str, str]]:
    z = active(ev, t)
    g = set(zip(z[z.in_u == 2].x, z[z.in_u == 2].y))
    if bridge:
        nb = collections.defaultdict(set)
        for r in z[(z.in_u == 1) & z.type.isin(["own", "co"])].itertuples():
            t48, ext = (r.x, r.y) if r.x in U else (r.y, r.x)
            nb[ext].add(t48)
        for s in nb.values():
            if 2 <= len(s) <= BRIDGE_MAX:
                g |= set(itertools.combinations(sorted(s), 2))
    return g


# ---------------------------------------------------------------- rule -> intervals
def minus24(t: str) -> str:
    return (pd.Timestamp(t) - pd.DateOffset(months=MONTHS)).strftime("%Y-%m-%d")


def off_day(d: str) -> str:
    """First day t whose 24-month window no longer reaches evidence dated d."""
    t = pd.Timestamp(d) + pd.DateOffset(months=MONTHS) - pd.Timedelta(days=3)
    while minus24(t.strftime("%Y-%m-%d")) <= d:
        t += pd.Timedelta(days=1)
    return t.strftime("%Y-%m-%d")


def intervals(g: pd.DataFrame) -> list[list[str]]:
    """g: rows of one (x, y, type) already in Nam's order. The last row of each date decides that date."""
    last = g.groupby("valid_from", sort=True).tail(1)  # stable: keeps the last row of each date in Nam's order
    days, on = list(last.valid_from), list(last.status != "ended")
    out: list[list[str]] = []
    for i, (d, ok) in enumerate(zip(days, on)):
        if not ok:
            continue
        end = min(off_day(d), days[i + 1]) if i + 1 < len(days) else off_day(d)
        if out and out[-1][1] == d:
            out[-1][1] = end
        else:
            out.append([d, end])
    return out


def on_at(iv: list[list[str]], t: str) -> bool:
    return any(a <= t < b for a, b in iv)


# ---------------------------------------------------------------- evidence (no verbatim quotes)
PERIOD = re.compile(r"^bctc:([A-Z0-9]{3})_(Q\d)_(\d{4})$")
BCTN = re.compile(r"^([A-Z0-9]{3})_(\d{4})_(\d+)$")
FILEPAGE = re.compile(r"^(\S+) p\.(\d+)$")


def evidence(rows: pd.DataFrame, news: dict[str, tuple[str, str, str]], live_ids: set[int]) -> list[dict]:
    """One edge's evidence, newest first. Consecutive BCTC rows with the same mechanism collapse into one period run."""
    items: list[dict] = []
    for r in rows.itertuples():
        live = r.Index in live_ids
        base = {
            "d": r.valid_from,
            "st": r.status,
            "s": r.sign,
            "src": r.src,
            "mech": r.mech,
            **({"live": True} if live else {}),
        }
        if r.src in BCTC_SRC:
            m, fp = PERIOD.match(r.id), FILEPAGE.match(r.ev)
            period = f"{m.group(2)}/{m.group(3)}" if m else r.id.removeprefix("bctc:")
            ref = {
                "kind": "bctc",
                "file": fp.group(1) if fp else r.ev.replace(" (vắng tên)", ""),
                "page": int(fp.group(2)) if fp else None,
                "period": period,
            }
            prev = items[-1] if items else None
            if (
                prev
                and prev["src"] == r.src
                and prev["mech"] == r.mech
                and prev["st"] == r.status
                and prev.get("live") == base.get("live")
            ):
                prev["to"], prev["n"] = r.valid_from, prev["n"] + 1
                # keep the first pointer; the last one goes to *_to (the UI hides it when it is after the viewed day)
                prev["ref"].update(period_to=period, file_to=ref["file"], page_to=ref["page"])
                continue
            items.append({**base, "n": 1, "ref": ref})
        elif r.src == "bctn":
            m = BCTN.match(r.id)
            items.append(
                {
                    **base,
                    "ref": {
                        "kind": "bctn",
                        "report": f"{m.group(1)} {m.group(2)}" if m else r.id,
                        "page": int(m.group(3)) if m else None,
                    },
                }
            )
        else:  # news (and anything live that is not BCTC): link + title, never the quote
            url, title, site = news.get(str(r.id), (None, None, None))
            items.append(
                {**base, "ref": {"kind": "news", "article": str(r.id), "url": url, "title": title, "site": site}}
            )
    return items[::-1]


# ---------------------------------------------------------------- layout
def layout(
    nodes: list[str], U: list[str], sector_of: dict[str, str], pairs: set[tuple[str, str]], g_all: nx.Graph
) -> dict[str, tuple[float, float]]:
    """Tickers: spring layout over ticker-ticker pairs (any time) + weak same-sector springs. Externals: around their
    tickers, tickers pinned, so the 48 layer and the full layer share the ticker positions."""
    h = nx.Graph()
    h.add_nodes_from(U)
    for a, b in pairs:
        h.add_edge(a, b, weight=1.0)
    for a, b in itertools.combinations(U, 2):
        if sector_of.get(a) == sector_of.get(b) and not h.has_edge(a, b):
            h.add_edge(a, b, weight=0.35)
    p48 = nx.spring_layout(h, seed=7, weight="weight", iterations=400, k=0.55)
    rng = np.random.default_rng(7)
    pos = {k: np.array(v) * 6.0 for k, v in p48.items()}
    for n in nodes:
        if n not in pos:
            nb = [m for m in g_all.neighbors(n) if m in pos and m in p48]
            c = pos[nb[0]] if nb else np.zeros(2)
            pos[n] = c + rng.normal(0, 0.6, 2)
    full = nx.spring_layout(g_all, pos=pos, fixed=U, seed=7, iterations=80, k=0.18)
    return {k: (round(float(v[0]), 3), round(float(v[1]), 3)) for k, v in full.items()}


# ---------------------------------------------------------------- main
def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def edge_id(x: str, y: str, t: str) -> str:
    return hashlib.sha1(f"{x}|{y}|{t}".encode()).hexdigest()[:12]


def check_dates(ev: pd.DataFrame, ivs: dict) -> list[str]:
    """Every date where active() can change: each evidence day, the day before, each interval end and the day before,
    plus every Sunday from the first evidence to a year after the last."""
    ds = set(ev.valid_from)
    for iv in ivs.values():
        for a, b in iv:
            ds |= {a, b}
    out = set(ds)
    for d in ds:
        out.add((date.fromisoformat(d) - timedelta(days=1)).isoformat())
    lo, hi = date.fromisoformat(min(ds)), date.fromisoformat(max(ds)) + timedelta(days=366)
    while lo <= hi:
        out.add(lo.isoformat())
        lo += timedelta(days=7)
    return sorted(out)


def build_intervals(ev: pd.DataFrame, verify: bool) -> dict[tuple[str, str, str], list[list[str]]]:
    ev = ev.sort_values(["valid_from", "id"])  # Nam's order (multi-key sort is stable)
    ivs = {k: intervals(g) for k, g in ev.groupby(["x", "y", "type"], sort=False)}
    if verify:
        bad = 0
        for t in check_dates(ev, ivs):
            ref = set(zip(*[active(ev, t)[c] for c in ("x", "y", "type")]))
            got = {k for k, iv in ivs.items() if on_at(iv, t)}
            bad += ref != got
        assert bad == 0, f"intervals differ from active() on {bad} dates"
    return ivs


def pairs_from_ivs(ivs, in_u, U, t, bridge=True) -> set[tuple[str, str]]:
    on = [k for k, iv in ivs.items() if on_at(iv, t)]
    g = {(x, y) for x, y, _ in on if in_u[(x, y)] == 2}
    if bridge:
        nb = collections.defaultdict(set)
        for x, y, ty in on:
            if in_u[(x, y)] == 1 and ty in ("own", "co"):
                t48, ext = (x, y) if x in U else (y, x)
                nb[ext].add(t48)
        for s in nb.values():
            if 2 <= len(s) <= BRIDGE_MAX:
                g |= set(itertools.combinations(sorted(s), 2))
    return g


def paths_from_ivs(ivs, in_u, U, t) -> tuple[set[tuple[str, str]], int]:
    """merged/code/pair_paths.py rule: direct ticker pairs + A-X-B via an unlisted X, both hops on at t, no `input` hop."""
    on = [k for k, iv in ivs.items() if on_at(iv, t)]
    direct = {(x, y) for x, y, _ in on if in_u[(x, y)] == 2}
    hops = collections.defaultdict(list)  # X -> [ticker per active hop]
    for x, y, ty in on:
        if in_u[(x, y)] == 1 and ty != "input":
            t48, ext = (x, y) if x in U else (y, x)
            hops[ext].append(t48)
    n_paths, via = 0, set()
    for ts in hops.values():
        for a, b in itertools.combinations(sorted(ts), 2):
            if a < b:
                n_paths += 1
                via.add((a, b))
    return direct | via, n_paths


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--frozen", type=Path, required=True)
    ap.add_argument("--live", type=Path, help="append-only weekly log, same columns; read if the file exists")
    ap.add_argument(
        "--news", type=Path, required=True, help="full_canonical_news_v2_4.parquet (article_id, url, title, source)"
    )
    ap.add_argument("--universe", type=Path, required=True, help="Stock_universe.json")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--nam", type=Path, help="Nam's own frozen edge_events.parquet: only for the parity fixture")
    ap.add_argument("--fixture", type=Path, help="write the vitest parity fixture here")
    ap.add_argument("--no-verify", action="store_true", help="skip the interval == active() proof (slow part)")
    a = ap.parse_args()

    uni = json.loads(a.universe.read_text(encoding="utf-8"))
    U = list(uni["symbols_list"])
    sectors = {k: c["name"].split(" (")[0] for k, c in uni["categories"].items()}
    sector_of = {s: k for k, c in uni["categories"].items() for s in c["symbols"]}

    frozen = pd.read_parquet(a.frozen)[COLS]
    frozen_day = re.search(r"(\d{4}-\d{2}-\d{2})", a.frozen.parent.name)
    frozen_day = frozen_day.group(1) if frozen_day else frozen.valid_from.max()
    live = pd.DataFrame(columns=COLS)
    if a.live and a.live.exists():
        live = pd.read_parquet(a.live)[COLS]
        early = live[live.valid_from <= frozen_day]
        assert early.empty, f"live rows must be dated after the freeze {frozen_day}: {early.id.tolist()[:5]}"
        assert not set(live.id) & set(frozen.id), "live ids collide with frozen ids"
    ev = pd.concat([frozen, live], ignore_index=True)
    live_ids = set(range(len(frozen), len(ev)))
    assert set(ev.in_u) <= {1, 2} and (ev.x < ev.y).all()

    ivs = build_intervals(ev, verify=not a.no_verify)
    in_u = dict(zip(zip(ev.x, ev.y), ev.in_u))
    for t in PARITY_DATES:  # bridges / no bridges, as in graph_report_merged.json
        assert pairs_from_ivs(ivs, in_u, set(U), t) == edges48(ev, t, set(U)), t
        assert pairs_from_ivs(ivs, in_u, set(U), t, False) == edges48(ev, t, set(U), False), t

    # nodes
    names: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for k, n in [*zip(ev.ka, ev.a), *zip(ev.kb, ev.b)]:
        names[k][n] += 1
    keys = sorted(set(ev.x) | set(ev.y) | set(U), key=lambda k: (k not in U, k))
    idx = {k: i for i, k in enumerate(keys)}
    g_all = nx.Graph()
    g_all.add_nodes_from(keys)
    g_all.add_edges_from(set(zip(ev.x, ev.y)))
    pairs_any = {(x, y) for (x, y), u in in_u.items() if u == 2}
    pos = layout(keys, U, sector_of, pairs_any, g_all)
    nodes = [
        {
            "id": k,
            "label": k if k in U else names[k].most_common(1)[0][0].strip(),
            "sector": sector_of.get(k),
            **({"t48": True} if k in U else {}),
            "p": pos[k],
        }
        for k in keys
    ]

    # edges + evidence
    news = pd.read_parquet(a.news, columns=["article_id", "url", "title", "source"]).drop_duplicates("article_id")
    news_map = {str(i): (u, t, s) for i, u, t, s in zip(news.article_id, news.url, news.title, news.source)}
    edges, ev_out = [], {}
    order = ev.sort_values(["valid_from", "id"])
    for (x, y, ty), g in order.groupby(["x", "y", "type"], sort=False):
        srcs = set(g.src)
        is_live = bool(set(g.index) & live_ids)
        graded = set(g[~g.index.isin(live_ids)].src) & NAM_SRC  # only frozen news/BCTN rows count as graded
        conf = "nam" if graded else "live" if is_live else "bctc"
        i = edge_id(x, y, ty)
        edges.append(
            {
                "id": i,
                "s": idx[x],
                "t": idx[y],
                "type": ty,
                "conf": conf,
                "src": sorted(srcs),
                "n": len(g),
                "on": ivs[(x, y, ty)],
                # [date, mech] of the news / annual-report / live rows: one "evidence star" each in the 3D view, with the
                # short mechanism for its tooltip (never the quote). BCTC quarters: one star per interval instead.
                "nd": [
                    [d, m]
                    for d, m in sorted(
                        zip(*[g[~g.src.isin(BCTC_SRC) | g.index.isin(live_ids)][c] for c in ("valid_from", "mech")])
                    )
                ],
            }
        )
        ev_out[i] = evidence(g, news_map, live_ids)
    assert len({e["id"] for e in edges}) == len(edges), "edge id collision"

    # T-059: no verbatim quote of a news / annual-report row may leave this script
    blob = json.dumps(
        [ev_out, edges], ensure_ascii=False
    )  # both output files: kg_graph.json carries mechanisms (nd) too
    nam_rows = ev[ev.src.isin(NAM_SRC) & (ev.ev.str.len() >= 20)]
    title = {i: (news_map.get(str(i)) or (None, ""))[1] or "" for i in nam_rows.id}
    leaked = [
        q for q, i in zip(nam_rows.ev, nam_rows.id) if q in blob and q not in title[i]
    ]  # a headline quote = the title, allowed
    assert not leaked, f"{len(leaked)} verbatim evidence quotes leaked, e.g. {leaked[:1]}"

    live_max = live.valid_from.max() if len(live) else None
    meta = {
        "frozen": frozen_day,
        "updated": live_max or frozen_day,
        "frozen_sha256": sha256(a.frozen),
        "events": len(ev),
        "events_live": len(live),
        "edges": len(edges),
        "nodes": len(nodes),
        "range": [ev.valid_from.min(), ev.valid_from.max()],
        "months": MONTHS,
        "built_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "credit": "Đồ thị tri thức của Nam (tin + BCTN, LLM đọc, đã chấm) gộp với cạnh BCTC (bảng thuyết minh, code đọc, chưa kiểm)",
    }
    graph = {"meta": meta, "sectors": sectors, "nodes": nodes, "edges": edges}

    a.out.mkdir(parents=True, exist_ok=True)
    for name, obj in (("kg_graph.json", graph), ("kg_evidence.json", ev_out)):
        raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode()
        (a.out / name).write_bytes(raw)
        print(
            f"{name}: {len(raw) / 1024:.0f} KB raw, {len(gzip.compress(raw, 6)) / 1024:.0f} KB gzip (the backend gzips it once in memory)"
        )
    print(f"{len(nodes)} nút, {len(edges)} cạnh (cặp × loại), {len(ev)} bằng chứng ({len(live)} live)")

    if a.fixture:  # vitest parity fixture: only what pairs/paths need (ticker-ticker + ticker-external, no evidence)

        def pack(evx: pd.DataFrame, iv: dict) -> dict:
            iu = dict(zip(zip(evx.x, evx.y), evx.in_u))
            ks = sorted({k for k in set(evx.x) | set(evx.y)})
            ix = {k: i for i, k in enumerate(ks)}
            exp = {
                t: {
                    "bridge": sorted("-".join(p) for p in pairs_from_ivs(iv, iu, set(U), t)),
                    "no_bridge": sorted("-".join(p) for p in pairs_from_ivs(iv, iu, set(U), t, False)),
                }
                for t in PARITY_DATES
            }
            paths = {}
            for t in PATH_DATES:
                pr, n = paths_from_ivs(iv, iu, set(U), t)
                paths[t] = {"pairs": sorted("-".join(p) for p in pr), "n_paths": n}
            # compact: externals are anonymous ("") and edges are [s, t, type, on]; the test expands them
            return {
                "nodes": [k if k in U else "" for k in ks],
                "edges": [[ix[x], ix[y], ty, v] for (x, y, ty), v in iv.items() if v],
                "expected": exp,
                "paths": paths,
            }

        fx = {"merged": pack(ev, ivs)}
        if a.nam:
            nam = pd.read_parquet(a.nam)[COLS]
            niv = build_intervals(nam, verify=not a.no_verify)
            for t in PARITY_DATES:
                assert pairs_from_ivs(niv, dict(zip(zip(nam.x, nam.y), nam.in_u)), set(U), t) == edges48(
                    nam, t, set(U)
                ), t
            fx["nam"] = pack(nam, niv)
        a.fixture.write_text(json.dumps(fx, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        for k, v in fx.items():
            print(
                k,
                {t: (len(e["bridge"]), len(e["no_bridge"])) for t, e in v["expected"].items()},
                {t: (len(p["pairs"]), p["n_paths"]) for t, p in v["paths"].items()},
            )
        print(f"fixture: {a.fixture.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
