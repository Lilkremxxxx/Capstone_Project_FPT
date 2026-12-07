"""Rút 150 cạnh mã-mã (phân tầng theo nguồn x loại) cho hai LLM chấm mù; kèm đoạn văn quanh bằng chứng. python KG/edge_sample.py"""
import json

import pandas as pd

import build_graph as G
import validate_v2 as V
from build_article_entity import OUT

e, _ = G.events()
e = e[e.in_u == 2].reset_index(drop=True)
q = {}
for f in (OUT / "rel/req").glob("*.json"):
    if f.name[:4] in ("news", "bctn") or f.name[:2] in ("nr", "br"):
        for r in json.loads(f.read_text()):
            q[str(r["id"])] = r
g = e.groupby(["src", "type"])
n = (g.size() / len(e) * 150).round().clip(lower=3).astype(int)
s = pd.concat([d.sample(min(len(d), n[k]), random_state=47) for k, d in g]).sample(frac=1, random_state=47)


def window(r):
    t = V.norm(q[r.id]["title"]) + " ‖ " + V.norm(q[r.id]["text"])
    pos = [t.find(V.norm(x)) for x in r.ev.split(" | ")]
    pos = [p for p in pos if p >= 0] or [0]
    return t[max(0, min(pos) - 500):max(pos) + 800]


if __name__ == "__main__":
    items = [{"n": i, "src": r.src, "a": r.a, "b": r.b, "type": r.type, "sign": r.sign, "status": r.status, "mech": r.mech, "ev": r.ev, "doc": window(r)}
             for i, r in enumerate(s.itertuples())]
    for i in range(0, len(items), 50):
        (OUT / f"rel/req/eg_{i // 50:03d}.json").write_text(json.dumps(items[i:i + 50], ensure_ascii=False, indent=0))
    s.reset_index(drop=True)[["id", "src", "a", "b", "type", "sign", "status", "batch"]].to_parquet(OUT / "edge_sample_key.parquet")
    print(len(items), "cạnh,", sum(len(x["doc"]) for x in items) // 3, "token", s.groupby("src").size().to_dict())
