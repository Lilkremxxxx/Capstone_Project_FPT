"""Hình cho báo cáo (không dùng giá/nhãn). python KG/figures.py -> KG/figs/*.png"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd

import build_graph as G
from build_article_entity import OUT

B, O, A, INK, MUT = "#257de0", "#f47230", "#00b894", "#191919", "#666666"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#cccccc", "savefig.dpi": 200})
FIG = OUT.parent / "figs"
# 1. Liên kết bài-mã (số từ link_quality.py, trọng số 1/xác suất rút)
Q = pd.read_csv(OUT / "link_quality.csv").groupby("do").gia_tri.apply(list)
fig, ax = plt.subplots(figsize=(7, 3.4))
lab = ["Cũ: một mã\nmỗi bài", "LLM trích sẵn\n(trước đây bị bỏ)", "Mới: LLM hoặc\ntên trong bài"]
for k, (name, col, v) in enumerate((("Precision", B, Q["P chặt"]), ("Recall", O, Q["R chặt"]))):
    x = [i + (k - .5) * .36 for i in range(3)]
    ax.bar(x, v, .33, color=col, label=name)
    for a, b in zip(x, v):
        ax.text(a, b + .015, f"{b:.3f}".replace(".", ","), ha="center", color=INK, fontsize=9)
ax.set_xticks(range(3), lab)
ax.set_ylim(0, 1.12)
ax.set_yticks([0, .25, .5, .75, 1], ["0", "0,25", "0,50", "0,75", "1"])
ax.grid(axis="y", color="#eeeeee")
ax.set_axisbelow(True)
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(.5, 1.2), ncol=2)
fig.text(.01, -.06, "120 bài useful, hai LLM chấm mù, trọng số 1/xác suất rút (định nghĩa chặt: P so với cả hai, R so với hợp của hai).", color=MUT, fontsize=8)
fig.savefig(FIG / "lien_ket_bai_ma.png", bbox_inches="tight")
# 2. Cạnh hiệu lực theo thời gian
ev = pd.read_parquet(OUT / "frozen_2026-12-02/edge_events.parquet")
ts = pd.date_range("2020-03-31", "2026-09-30", freq="QE").strftime("%Y-%m-%d")
grp = {"own": "Sở hữu, chung chủ", "co": "Sở hữu, chung chủ", "credit": "Tín dụng"}
rows = []
for t in ts:
    z = G.active(ev[ev.in_u == 2], t)
    rows.append({"t": t, **z.assign(g=z.type.map(grp).fillna("Khác")).drop_duplicates(["x", "y", "g"]).g.value_counts().to_dict()})
d = pd.DataFrame(rows).set_index("t").fillna(0)
fig, ax = plt.subplots(figsize=(7, 3.3))
for name, col in (("Tín dụng", B), ("Khác", O), ("Sở hữu, chung chủ", A)):
    ax.plot(pd.to_datetime(d.index), d[name], color=col, lw=2, label=name)
    ax.annotate(name, (pd.to_datetime(d.index[-1]), d[name].iloc[-1]), xytext=(6, 0), textcoords="offset points", va="center", fontsize=9, color=INK)
ax.grid(axis="y", color="#eeeeee")
ax.set_ylabel("Số cặp mã có cạnh hiệu lực")
ax.legend(frameon=False, loc="upper left", fontsize=8)
fig.savefig(FIG / "canh_theo_thoi_gian.png", bbox_inches="tight")
# 3. Đồ thị 30/06/2025
z = G.active(ev[ev.in_u == 2], "2025-06-30").drop_duplicates(["x", "y", "type"])
g = nx.Graph()
pri = {"own": 3, "co": 2, "credit": 1}
for r in z.itertuples():
    k = pri.get(r.type, 0)
    if not g.has_edge(r.x, r.y) or g[r.x][r.y]["k"] < k:
        g.add_edge(r.x, r.y, k=k)
H = g.subgraph(max(nx.connected_components(g), key=len))
p = nx.kamada_kawai_layout(H, scale=1)
for i, c in enumerate(c for c in nx.connected_components(g) if not set(c) <= set(H)):
    for j, v in enumerate(sorted(c)):
        p[v] = (-1.0 + .17 * j, -1.22 - .15 * i)
fig, ax = plt.subplots(figsize=(11, 8.4))
for ks, col, st, lw, name in (((0,), O, "solid", .9, "Khác"), ((1,), B, "solid", 1.4, "Tín dụng"), ((2, 3), A, "solid", 3, "Sở hữu, chung chủ")):
    nx.draw_networkx_edges(g, p, ax=ax, edgelist=[(a, b) for a, b, q in g.edges(data="k") if q in ks], edge_color=col, width=lw, style=st, label=name)
nx.draw_networkx_nodes(g, p, ax=ax, node_color="white", edgecolors="#888888", node_size=430)
nx.draw_networkx_labels(g, p, ax=ax, font_size=7.5, font_color=INK)
ax.legend(frameon=False, loc="lower right", fontsize=9)
ax.axis("off")
fig.savefig(FIG / "do_thi_2025.png", bbox_inches="tight")
print(d.iloc[[5, 9, 13, 17, 21]].to_string(), g.number_of_nodes(), g.number_of_edges())
