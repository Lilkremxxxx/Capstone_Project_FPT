"""Chất lượng liên kết bài-mã trên 120 bài gold (hai LLM chấm mù), trọng số = 1 / xác suất được rút. python KG/link_quality.py -> data/link_quality.csv
Mẫu 300 bài (seed 47): 150 bài 2-6 mã + 50 bài có mã chỉ khớp chữ (trong số còn lại) + 100 bài một mã; 120 bài dùng là lát ngẫu nhiên của mẫu đó.
Bài >= 7 mã không có mã chỉ-khớp-chữ có xác suất 0 -> nằm ngoài khung đo. Dùng lại agree.kappa/f1."""
import json

import numpy as np
import pandas as pd

import agree
from build_article_entity import OUT

L = lambda s: {str(x["id"]): x["ent"] for f in sorted(OUT.glob(f"rel/out/gs_*.{s}.json")) for x in json.loads(f.read_text())}
A, B = L("G1"), L("G2")
e = pd.read_parquet(OUT / "frozen_2026-12-02/article_entity.parquet")
e = e[e.in_universe].assign(i=lambda x: x.article_id.astype(str))
U = set(e.ticker)
us = e[e.article_useful]
n = us.groupby("i").ticker.nunique()
tx = set(us[~us.by_llm & us.by_text & ~us.is_assigned].i)
multi, one = n.between(2, 6), n == 1
pm, pt, po = 150 / multi.sum(), 50 / len(tx), 100 / one.sum()
pi_dict = {}
for i in n.index:
    if one[i]:
        pi_dict[i] = po
    elif multi[i] and i in tx:
        pi_dict[i] = 1 - (1 - pm) * (1 - pt)
    elif multi[i]:
        pi_dict[i] = pm
    elif i in tx:
        pi_dict[i] = pt
    else:
        pi_dict[i] = 0
pi = pd.Series(pi_dict)
g = e[e.i.isin(A)]
w = 1 / pi[sorted(A)]
gold = {k: {(i, t) for i in X for t in X[i] if t in U} for k, X in (("a", A), ("b", B))}
both, uni = gold["a"] & gold["b"], gold["a"] | gold["b"]
sets = {"cũ: mã được gán": g[g.is_assigned], "LLM có sẵn": g[g.by_llm | g.is_assigned], "mới: LLM hoặc tên": g[g.by_llm | g.by_text | g.is_assigned]}
sets = {k: set(zip(v.i, v.ticker)) for k, v in sets.items()}


def pr(S, ids):
    cnt = pd.Series(ids).value_counts()
    W = lambda Z: sum(w[i] * cnt.get(i, 0) for i, _ in Z)
    return [W(S & uni) / W(S), W(S & both) / W(both), W(S & both) / W(S), W(S & uni) / W(uni)]


ids = sorted(A)
rng = np.random.default_rng(0)
boots = [rng.choice(ids, len(ids)) for _ in range(1000)]
rows = []
for k, S in sets.items():
    b = np.array([pr(S, x) for x in boots])
    for m, v, lo, hi in zip(("P dễ", "R dễ", "P chặt", "R chặt"), pr(S, ids), *np.percentile(b, [2.5, 97.5], axis=0)):
        rows.append({"cach": k, "do": m, "gia_tri": v, "lo": lo, "hi": hi})
t = pd.DataFrame(rows)
t.to_csv(OUT / "link_quality.csv", index=False)
print("khung đo:", int((pi > 0).sum()), "/", len(pi), "bài useful; mẫu", len(ids), "trọng số", w.round(0).value_counts().to_dict())
print(t.round(3).to_string(index=False))
print("F1 liên kết %.3f" % agree.f1(gold["a"], gold["b"]))
