"""Đồng thuận hai người chấm cạnh + độ nhạy trên cạnh giả. python KG/edge_report.py"""
import json

import pandas as pd

from agree import kappa
from build_article_entity import OUT

L = lambda p, s: {x["n"]: x for f in sorted((OUT / "rel/out").glob(f"{p}_*.{s}.json")) for x in json.loads(f.read_text())}
k = pd.read_parquet(OUT / "edge_sample_key.parquet")
A, B = L("eg", "E1"), L("eg", "E2")
assert len(A) == len(B) == len(k)
# n là chỉ số 0..154 liên tục qua các lô (edge_sample.py đánh số trên toàn mẫu)
p = [(A[i]["sup"], B[i]["sup"]) for i in sorted(A)]
print("cạnh:", len(p), "| yes E1 %.3f E2 %.3f" % (sum(a == "yes" for a, _ in p) / len(p), sum(b == "yes" for _, b in p) / len(p)),
      "| cả hai yes %.3f | ít nhất một không yes %d" % (sum(a == b == "yes" for a, b in p) / len(p), sum(a != "yes" or b != "yes" for a, b in p)),
      "| trùng %.3f kappa %.3f" % kappa([(a == "yes", b == "yes") for a, b in p]))
for col in ("src", "type"):
    print(col, {t: (len(i), round(sum(A[n]["sup"] == "yes" and B[n]["sup"] == "yes" for n in i) / len(i), 2)) for t, i in k.groupby(col).groups.items()})
print("loại/dấu/trạng thái sai theo ít nhất một người:", [sum(A[n][c] == "no" or B[n][c] == "no" for n in A) for c in ("type_ok", "sign_ok", "status_ok")])
d = OUT / "decoy_key.parquet"
E = L("ed", "E3")
if E:
    q = pd.read_parquet(d).set_index("n").decoy
    real = [n for n in E if q[n] == ""]
    print("cạnh thật bị chấm khác yes:", sum(E[n]["sup"] != "yes" for n in real), "/", len(real))
    for t in ("pair", "type", "sign"):
        f = [n for n in E if q[n] == t]
        hit = {"pair": lambda x: x["sup"] != "yes", "type": lambda x: x["type_ok"] == "no" or x["sup"] == "no", "sign": lambda x: x["sign_ok"] == "no" or x["sup"] == "no"}[t]
        print("cạnh giả", t, "bắt được", sum(hit(E[n]) for n in f), "/", len(f))
else:
    print("chưa có E3")
