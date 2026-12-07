"""Assert-based self-checks on out/edges.parquet. Run: python code/selfcheck.py  (prints PASS lines, fails loudly)."""
import re
import sys

import pandas as pd

from common import EDGE_COLS, OUT
from graph import load, snapshot

sys.stdout.reconfigure(encoding="utf-8")
nodes, e = load()
ok = lambda msg: print("PASS", msg)

# 0. schema
assert list(e.columns) == EDGE_COLS and set(e.confidence) <= {"verified", "extracted", "statistical", "hypothesis"}
assert e[e.pit_safe].valid_from.notna().all() and set(e.src) | set(e.dst) <= set(nodes.id)
ok(f"schema: {len(e)} edges, {len(nodes)} nodes, all endpoints are nodes")

b = e[(e.source == "bctc_notes") & e.pit_safe]
vic_sub = lambda d: snapshot(d, b).query("dst == 'VIC' and rel_type == 'subsidiary_of'")

# 1. VRE leaves VIC's subsidiary list in 2024 (SDI sold Mar-Sep 2024), then sits as an ~18.82% associate
assert "VRE" in set(vic_sub("2023-12-31").src)
for d in ("2024-06-30", "2024-09-30", "2024-12-31", "2025-06-30"):
    assert "VRE" not in set(vic_sub(d).src), d
obs = pd.read_parquet(OUT / "_bctc_obs.parquet")
v24 = obs[(obs.reporter == "VIC") & (obs.eid == "VRE") & obs.filing_id.str.contains("2024")]
assert "sub" not in set(v24.cls), v24
a = snapshot("2025-06-30", b).query("src == 'VRE' and dst == 'VIC' and rel_type == 'associate_of'")
assert len(a) == 1 and abs(a.value.iloc[0] - 18.82) < 0.01
vre_end = b.query("src == 'VRE' and dst == 'VIC' and rel_type == 'subsidiary_of'").valid_to.max().date()
ok(f"VRE: VIC subsidiary until {vre_end}"
   f", no 2024 filing lists it as subsidiary, associate {a.value.iloc[0]}% at 2025-06-30")

# 2. VinSpeed is never a VIC subsidiary; it appears as an other investment
vs = e[e.src.eq("co:vinspeed") | e.dst.eq("co:vinspeed")]
assert not ((vs.rel_type == "subsidiary_of") & vs.dst.eq("VIC")).any()
assert ((vs.rel_type == "invests_in") & vs.src.eq("VIC") & (vs.source == "bctc_notes")).any()
ok("VinSpeed: no subsidiary_of edge to VIC; VIC -invests_in-> VinSpeed from 16.2 'đầu tư góp vốn vào đơn vị khác'")

# 3. VIC's interest in VHM stays in a plausible band in every period
vhm = b.query("src == 'VHM' and dst == 'VIC' and rel_type == 'subsidiary_of'")
assert len(vhm) and vhm.value.between(66, 75).all(), vhm.value.tolist()
ok(f"VHM interest of VIC per run: {sorted(vhm.value.round(2).tolist())}")

# 4. HPG -> Vin rail steel stays a hypothesis
sup = e[(e.rel_type == "supplies") & e.src.eq("HPG")]
assert len(sup) and (sup.confidence == "hypothesis").all()
ok(f"HPG supplies edges: {len(sup)}, all hypothesis ({sup.valid_from.dt.date.tolist()})")

# 5. PIT: no pit_safe edge in a snapshot has valid_from after the snapshot date; snapshot-only edges never leak in
for d in pd.date_range("2020-03-31", "2026-11-30", freq="QE"):
    s = snapshot(d, e)
    assert s.pit_safe.all() and (s.valid_from <= d).all() and (s.valid_to.isna() | (s.valid_to > d)).all(), d
cm = e[e.rel_type == "co_moves_with"]
end = pd.to_datetime(cm.evidence.str.extract(r"\.\.(\d{4}-\d{2}-\d{2})")[0])
assert (end < cm.valid_from).all()
ok("PIT: 27 quarter-end snapshots clean; every co-movement window ends before its valid_from")

# 6. hand-check precision (verdicts written after reading the PDF pages, out/handcheck_verdicts.csv)
hc = pd.read_csv(OUT / "handcheck_verdicts.csv")
r = hc[hc.row != "extra"]
strict = (r.verdict == "correct").mean()
assert len(r) == 20 and strict >= 0.8
ok(f"hand-check: {int((r.verdict == 'correct').sum())}/20 fully correct; "
   f"{int(r.verdict.isin(['correct', 'name_garbled']).sum())}/20 right relation type and %; "
   f"{int(r.verdict.ne('wrong_value').sum())}/20 right pair and %")
