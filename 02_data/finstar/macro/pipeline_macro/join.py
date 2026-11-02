"""Ghép feature vĩ mô vào từng mẫu của samples_index.parquet (cùng thứ tự), lấy đúng tại ngày t của mẫu."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .features import FEATURE_GROUP


def tokens_long(raw: pd.DataFrame, z: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    parts = []
    for c in cols:
        g = FEATURE_GROUP[c]
        age = raw[f"{g}_age_days"].astype("float64")
        mask = ((raw[f"m_{g}"] == 1) | raw[c].isna()).astype("int8")
        parts.append(pd.DataFrame({
            "date": raw.index, "name": c,
            "value_raw": raw[c].astype("float32").values, "value_z": z[c].astype("float32").values,
            "age_days": age.astype("float32").values, "age_log": np.log1p(age).astype("float32").values,
            "mask": mask.values,
        }))
    return pd.concat(parts, ignore_index=True).sort_values(["date", "name"], kind="stable").reset_index(drop=True)


def sample_arrays(samples: pd.DataFrame, raw: pd.DataFrame, z: pd.DataFrame, cols: list[str]):
    dates = pd.to_datetime(samples["date"]).dt.normalize()
    missing = ~dates.isin(raw.index)
    if missing.any():
        raise ValueError(f"{int(missing.sum())} mẫu có ngày không thuộc lịch phiên VN")
    pos = raw.index.get_indexer(dates)
    X = z[cols].to_numpy(dtype="float32")[pos]
    age = np.stack([raw[f"{FEATURE_GROUP[c]}_age_days"].to_numpy(dtype="float32") for c in cols], axis=1)[pos]
    mask = np.stack([((raw[f"m_{FEATURE_GROUP[c]}"] == 1) | raw[c].isna()).to_numpy() for c in cols], axis=1)[pos]
    return X, age, mask.astype("int8")
