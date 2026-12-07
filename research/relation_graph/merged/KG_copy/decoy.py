"""Cạnh giả để đo độ nhạy của người chấm. python KG/decoy.py -> req/ed_000.json (80 mục: 40 thật chưa dùng, 40 giả), key ở data/decoy_key.parquet
Giả: (a) đổi một bên sang mã khác CÓ nhắc trong cùng doc; (b) đổi loại sang loại khác; (c) đảo dấu (chỉ khi dấu + / -)."""
import json
import random

import pandas as pd

import edge_sample as S
import validate_v2 as V
from build_article_entity import OUT

rng = random.Random(48)
used = set(pd.read_parquet(OUT / "edge_sample_key.parquet").apply(lambda r: (r.id, r.a, r.b, r.type), axis=1))
pool = [r for r in S.e.sample(frac=1, random_state=48).itertuples() if (r.id, r.a, r.b, r.type) not in used]
items, n_real, n_fake = [], 0, 0
for r in pool:
    doc = S.window(r)
    base = {"src": r.src, "a": r.a, "b": r.b, "type": r.type, "sign": r.sign, "status": r.status, "mech": r.mech, "ev": r.ev, "doc": doc}
    if n_real < 40:
        items.append(({**base, "decoy": ""}, r.type))
        n_real += 1
        continue
    if n_fake >= 40:
        break
    k = n_fake % 3
    if k == 0:
        alt = sorted(V.FIND(doc) - {r.a, r.b})
        if not alt:
            continue
        it = {**base, "b": rng.choice(alt), "decoy": "pair"}
    elif k == 1:
        it = {**base, "type": rng.choice([t for t in ("own", "credit", "trade", "compete", "coop") if t != r.type]), "decoy": "type"}
    else:
        if r.sign not in "+-":
            continue
        it = {**base, "sign": "-" if r.sign == "+" else "+", "decoy": "sign"}
    items.append((it, None))
    n_fake += 1
rng.shuffle(items)
out, key = [], []
for n, (it, _) in enumerate(items):
    d = it.pop("decoy")
    key.append({"n": n, "decoy": d})
    out.append({"n": n, **it})
(OUT / "rel/req/ed_000.json").write_text(json.dumps(out, ensure_ascii=False, indent=0))
pd.DataFrame(key).to_parquet(OUT / "decoy_key.parquet", index=False)
print(len(out), pd.DataFrame(key).decoy.value_counts().to_dict())
