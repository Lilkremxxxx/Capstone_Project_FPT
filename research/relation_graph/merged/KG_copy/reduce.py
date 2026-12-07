"""§47e: cắt phần chưa đọc. python KG/reduce.py -> req/nr_*.json (tin), br_*.json (BCTN), gs_*.json (gold 120, chỉ số)."""
import itertools
import json
import re

import pandas as pd

import make_requests as M
import validate_v2 as V
from build_article_entity import OUT, SRC

REQ = OUT / "rel/req"
ok = [f.name.split(".")[0] for f in sorted((OUT / "rel/out").glob("news_*.P.json")) if not V.check(f.name.split(".")[0], "P")[2]]
load = lambda bs: [r for b in bs for r in json.loads((REQ / f"{b}.json").read_text())]
t = pd.read_parquet(SRC, columns=["article_id", "publish_time"]).drop_duplicates("article_id").set_index("article_id").publish_time
half = lambda i: t[i][:4] + ("a" if int(t[i][5:7]) <= 6 else "b")


def pairs(r):
    return {p for s in re.split(r"(?<=[.!?])\s+", r["title"] + ". " + r["text"]) if M.VERB.search(s)
            for p in itertools.combinations(sorted(V.FIND(s)), 2)}


seen = {(p, half(r["id"])) for r in load(ok) for p in pairs(r)}
keep = []
for r in sorted(load([f.stem for f in sorted(REQ.glob("news_*.json")) if f.stem not in ok]), key=lambda r: t[r["id"]]):
    new = {(p, half(r["id"])) for p in pairs(r)} - seen
    if new:
        keep.append(r)
        seen |= new
M.write("nr", keep, 40)
c = pd.read_parquet(OUT / "bctn_candidates.parquet")
kw = ["sub", "holder", "related", "credit", "person"]
c = c[c[kw].any(axis=1)].assign(s=lambda d: d[kw].sum(axis=1)).sort_values(["s", "page"], ascending=[False, True])
one = {f"{r.a}_{r.year}_{r.page}" for r in c.drop_duplicates(["a", "b", "year"]).itertuples()}
done = {r["id"] for r in load(["bctn_000"])}
M.write("br", [r for r in load([f.stem for f in sorted(REQ.glob("bctn_*.json"))]) if r["id"] in one and r["id"] not in done], 12)
M.write("gs", load([f.stem for f in sorted(REQ.glob("gold_*.json"))])[:120], 40)
