"""F1 bước 2a: quét rò rỉ đơn biến cho token_features_v1 (gói FinSTAR_train_data_v1).

Mỗi cột giá trị, mỗi đoạn (train trước 2023, năm 2023, năm 2024, val): Spearman với excess_return_5d (gộp mẫu)
và AUC FLAT/còn lại. Với kỳ hạn 5 phiên, |IC| > 0,08 hoặc AUC lệch 0,5 hơn 0,10 trên cả val là "quá tốt", cần kiểm thời điểm.

python t0_token_scan.py   ->  runs/t0/token_scan.csv (+ in các cột bị cờ)
"""
import json
import os

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score

from finstar_train import data

TOK = os.path.join(data.TRAIN_DIR, "FinSTAR_train_data_v1", "FinSTAR_train_data_v1", "data", "token_features_v1")
GROUPS = ["tech", "trade", "esg", "media", "bctc", "macro", "cal"]


def load_tokens(sample_ids):
    """DataFrame cột giá trị (tên theo spec) + cột mask `mk_<tên>`, theo thứ tự sample_ids; thêm id phân loại."""
    tf = pd.read_parquet(os.path.join(TOK, "token_features.parquet")).set_index("sample_id").loc[sample_ids]
    spec = json.load(open(os.path.join(TOK, "token_spec.json"), encoding="utf-8"))
    parts = []
    for g in GROUPS:
        cols = spec["groups"][g]["columns"]
        parts.append(pd.DataFrame(np.stack(tf[g]).astype(np.float32), columns=cols))
        parts.append(pd.DataFrame(np.stack(tf[f"{g}_mask"]).astype(np.float32), columns=[f"mk_{c}" for c in cols]))
    ids = tf[["sector_id", "cal_dow", "cal_month"]].reset_index(drop=True).astype("category")
    return pd.concat(parts + [ids], axis=1)


def main():
    df = data.load([])
    T = load_tokens(df["sample_id"])
    d = pd.to_datetime(df["date"])
    tr = (df["split"] == "train").to_numpy()
    seg = {"train<2023": tr & (d < "2023-01-01").to_numpy(), "2023": tr & ((d >= "2023-01-09") & (d < "2024-01-01")).to_numpy(),
           "2024": tr & ((d >= "2024-01-09") & (d < "2025-01-01")).to_numpy(), "val": (df["split"] == "val").to_numpy()}
    ex, flat = df["excess_return_5d"].to_numpy(), (df["y"] == 0).to_numpy()
    rows = []
    for c in [c for c in T.columns if not c.startswith("mk_") and T[c].dtype != "category"]:
        x = T[c].to_numpy()
        r = {"col": c, "nonzero": float((x != 0).mean())}
        for k, m in seg.items():
            ok = m & (T.get(f"mk_{c}", pd.Series(1, index=T.index)).to_numpy() > 0)
            xs = x[ok]
            r[f"ic_{k}"] = spearmanr(xs, ex[ok]).statistic if ok.sum() > 100 and np.ptp(xs) > 0 else np.nan
            r[f"aucF_{k}"] = roc_auc_score(flat[ok], xs) if ok.sum() > 100 and np.ptp(xs) > 0 else np.nan
        rows.append(r)
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(data.RUNS, "t0", "token_scan.csv"), index=False)
    flag = R[(R["ic_val"].abs() > 0.08) | ((R["aucF_val"] - 0.5).abs() > 0.10) |
             (R[["ic_2023", "ic_2024"]].abs() > 0.08).any(axis=1)]
    pd.set_option("display.width", 250)
    print(f"{len(R)} cột; bị cờ {len(flag)}:")
    print(flag.round(3).to_string(index=False))
    print("\nTop |IC| trung bình 3 đoạn đánh giá:")
    R["ic_mean"] = R[["ic_2023", "ic_2024", "ic_val"]].mean(axis=1)
    print(R.reindex(R["ic_mean"].abs().sort_values(ascending=False).index).head(15)[
        ["col", "nonzero", "ic_train<2023", "ic_2023", "ic_2024", "ic_val", "aucF_2023", "aucF_2024", "aucF_val"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
