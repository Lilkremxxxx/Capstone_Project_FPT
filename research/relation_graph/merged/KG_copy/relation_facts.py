"""Dữ kiện quan hệ cho phần giải thích: (mã, phiên) -> câu có ngày và nguồn. Không train, không đọc nhãn.
python KG/relation_facts.py -> data/relation_facts.parquet (mọi dòng train+val), data/relation_facts_vidu.md
Câu = cạnh hiệu lực ở phiên t mà đầu kia có bài tone <= -1 hoặc >= +1 trong 5 phiên đến t (chỉ khi hàng xóm có chuyện thì mới đáng nói)."""
import numpy as np
import pandas as pd

import kg_features as K

NAME = {"own": "sở hữu", "co": "chung chủ / lãnh đạo", "credit": "tín dụng", "trade": "mua bán", "coop": "hợp tác", "deal": "giao dịch cổ phần / dự án",
        "compete": "cạnh tranh", "legal": "pháp lý"}
E = K.env()
tone = pd.read_parquet(K.R.TASK / "data/news_tone/tone_gemini.parquet")
pos = {pd.Timestamp(x).strftime("%Y-%m-%d"): i for i, x in enumerate(E["days"])}
tone["i"] = tone.effective_trade_date.astype(str).str[:10].map(pos)
hot = tone[tone.i.notna() & (tone.tone.abs() >= 1)].sort_values(["i", "tone"], key=lambda s: s.abs() if s.name == "tone" else s)
by = {}
for r in hot.itertuples():
    by.setdefault(r.ticker, []).append((int(r.i), int(r.tone), r.title))
ev48 = E["ev"][(E["ev"].in_u == 2) & E["ev"].type.isin(NAME)]
rows = []
for i, d in enumerate(E["days"]):
    t = pd.Timestamp(d).strftime("%Y-%m-%d")
    z = K.G.active(ev48, t)
    for r in z.itertuples():
        for a, b in ((r.x, r.y), (r.y, r.x)):
            n = [h for h in by.get(b, []) if i - 4 <= h[0] <= i]
            if n:
                h = max(n, key=lambda q: (abs(q[1]), q[0]))
                rows.append((a, t, b, r.type, r.valid_from, r.src, h[1], f"{b} có quan hệ {NAME[r.type]} với {a} ({r.mech}; nguồn {'tin' if r.src == 'news' else 'báo cáo thường niên'} "
                             f"hiệu lực {r.valid_from}). Tin {'xấu' if h[1] < 0 else 'tốt'} về {b} trong 5 phiên: \"{h[2]}\"."))
f = pd.DataFrame(rows, columns=["ticker", "date", "other", "type", "edge_from", "edge_src", "tone", "text_vi"])
assert (f.edge_from <= f.date).all()
f.to_parquet(K.KG / "data/relation_facts.parquet", index=False)
n = len(E["meta"])
cov = len(f.drop_duplicates(["ticker", "date"]))
print("dữ kiện", len(f), "| dòng (mã, phiên) có dữ kiện", cov, "/", n, round(cov / n, 3), "| TB mỗi dòng có:", round(len(f) / cov, 2))
pick = [("HAG", "credit"), ("VRE", "own"), ("TCB", "own"), ("DPM", "trade"), ("VHM", "own"), ("CII", "credit"), ("NVL", "credit"), ("FRT", "own"), ("KBC", "credit"), ("VND", "credit")]
out = ["# Ví dụ dữ kiện quan hệ (tự động, chưa người soát)\n"]
for tk, ty in pick:
    s = f[(f.ticker == tk) & (f.type == ty) & (f.tone <= -1)]
    if len(s):
        r = s.iloc[len(s) // 2]
        out.append(f"- **{tk}, phiên {r.date}:** {r.text_vi}")
(K.KG / "data/relation_facts_vidu.md").write_text("\n".join(out) + "\n")
print("\n".join(out[:7]))
