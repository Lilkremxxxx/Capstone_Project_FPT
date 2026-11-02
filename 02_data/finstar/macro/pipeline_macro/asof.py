"""As-of join theo ngày khả dụng: với phiên t, lấy quan sát có obs_date lớn nhất trong các dòng avail_date <= t.

Không forward-fill ngầm: mỗi giá trị đi kèm obs_date nguồn, từ đó tính age_days = t - obs_date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def asof_join(T: pd.DatetimeIndex, obs: pd.DataFrame, cols: list[str], max_age_days: int) -> pd.DataFrame:
    """obs: cột obs_date, avail_date, *cols. Trả DataFrame chỉ mục T với cols, obs_date, age_days, mask."""
    left = pd.DataFrame({"date": pd.DatetimeIndex(T)})
    out = left.copy()
    if obs is None or len(obs) == 0:
        for c in cols:
            out[c] = np.nan
        out["obs_date"] = pd.NaT
        out["age_days"] = np.nan
        out["mask"] = 1
        return out.set_index("date")
    r = obs[["obs_date", "avail_date", *cols]].sort_values(["avail_date", "obs_date"])
    # Dòng không thể là "mới nhất" (obs_date nhỏ hơn một dòng khả dụng sớm hơn) bị bỏ; trong cùng avail_date giữ obs_date lớn nhất
    r = r[r["obs_date"] >= r["obs_date"].cummax()].drop_duplicates("avail_date", keep="last")
    left_sorted = left.sort_values("date")
    m = pd.merge_asof(left_sorted, r, left_on="date", right_on="avail_date", direction="backward")
    m = m.set_index("date").reindex(pd.DatetimeIndex(T))
    age = (m.index.to_series() - m["obs_date"]).dt.days.astype("float64")
    if (age < 0).any():
        raise AssertionError("as-of trả quan sát có ngày sau phiên t (age_days âm)")
    bad = m["obs_date"].isna() | (age > max_age_days)
    out = m[cols].copy()
    out.loc[bad.values, cols] = np.nan
    out["obs_date"] = m["obs_date"]
    out["age_days"] = age.where(m["obs_date"].notna())
    out["mask"] = bad.astype("int8").values
    out.index.name = "date"
    return out
