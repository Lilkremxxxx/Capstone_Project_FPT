"""Write VI_DU_TANG1.md: layer-1 narratives of a few hand-picked + random samples, for human review.

The label is printed only to help the reviewer; layer 1 never uses it.
"""
import os

import pandas as pd

from common import ROOT, work

PICKED = ["VIC_20250312", "PNJ_20260915", "ACB_20250114", "NVL_20221115", "ITA_20230315"]
LABEL = {1: "UP (vượt thị trường ≥ 1 điểm %)", 0: "DOWN (kém thị trường ≥ 1 điểm %)", -1: "FLAT (chênh lệch < 1 điểm %)"}
COLS = ["gt_ohlcv_vi", "gt_market_vi", "gt_news_vi", "gt_bctc_vi", "gt_sector_vi", "gt_esg_vi", "gt_memory_vi"]


def main():
    sk = work("skeleton")[["sample_id", "ticker", "date", "split", "label_direction", "excess_return_5d"]]
    g = sk.merge(work("gt_layer1"), on="sample_id")
    rnd = (g[~g.sample_id.isin(PICKED)].groupby("label_direction", group_keys=False)
           .apply(lambda d: d.sample(1, random_state=7)))  # one random sample per label
    rows = pd.concat([g[g.sample_id.isin(PICKED)], rnd])
    out = ["# Ví dụ ground truth tầng 1 (tự sinh bằng `scripts/07_layer1_examples.py`)", "",
           "Mỗi ví dụ là các đoạn thuyết minh theo modality của một mẫu (mã, phiên). ESG chưa có (chờ dữ liệu).",
           "Nhãn chỉ in ra để bạn đối chiếu; tầng 1 **không** dùng nhãn khi viết.", ""]
    for r in rows.itertuples():
        out += [f"## {r.ticker}, phiên {r.date:%d/%m/%Y} (`{r.sample_id}`, tập {r.split})", "",
                f"Nhãn thực tế 5 phiên sau: **{LABEL[r.label_direction]}**, excess {r.excess_return_5d:+.2f} điểm %", ""]
        out += [f"- {getattr(r, c)}" for c in COLS if isinstance(getattr(r, c), str)]
        out.append("")
    path = os.path.join(ROOT, "VI_DU_TANG1.md")
    open(path, "w", encoding="utf-8").write("\n".join(out))
    print(len(rows), "examples ->", path)


if __name__ == "__main__":
    main()
