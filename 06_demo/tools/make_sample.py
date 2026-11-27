"""Cắt dữ liệu mẫu cho 06_demo từ bảng train đầy đủ (chỉ chạy được trên máy có bảng train, ví dụ PC1).

Chỉ lấy dòng train và val, không bao giờ lấy test hay embargo. Chia đều theo nhãn, seed cố định nên chạy lại ra đúng mẫu cũ.

  python tools/make_sample.py --parquet <đường dẫn ready_to_train_v4_4.parquet>
"""
import argparse
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "sample_data"
PER_CELL = 40  # mỗi (split, nhãn) 40 dòng: train 3 nhãn + val 3 nhãn = 240 dòng
CSV_COLS = ["sample_id", "ticker", "date", "split", "label_direction", "excess_return_5d", "kich_ban", "n_selected",
            "fact_sheet_vi", "explanation_vi", "audit_ok"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parquet", required=True)
    a = ap.parse_args()
    df = pd.read_parquet(a.parquet)
    df = df[df["split"].isin(["train", "val"]) & df["head2_mask"]]
    df = df.drop(columns=[c for c in df if c.startswith("raw_")])  # giá gốc nhà cung cấp: bỏ như nhánh dataset (T-059)
    assert not df["split"].str.startswith(("test", "embargo")).any()
    s = (df.groupby(["split", "label_direction"]).sample(PER_CELL, random_state=0)
           .sort_values(["date", "ticker"]).reset_index(drop=True))
    OUT.mkdir(exist_ok=True)
    s.to_parquet(OUT / "sample_train_val.parquet", index=False)
    s[CSV_COLS].to_csv(OUT / "sample_train_val.csv", index=False, encoding="utf-8-sig")  # utf-8-sig: Excel đọc đúng tiếng Việt
    print(f"{len(s)} dòng -> {OUT}", s.groupby(["split", "label_direction"]).size().to_dict())


if __name__ == "__main__":
    main()
