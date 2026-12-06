"""Trạng thái thị trường tại phiên t, chỉ dùng dữ liệu ≤ t (mục 7.5), và giai đoạn zigzag (hồi cứu, hindsight = 1)."""
from __future__ import annotations

import numpy as np
import pandas as pd

VOL_MIN_HISTORY = 250
DD_THRESHOLD = -0.10
ZIGZAG = 0.20


def regime_state(vni: pd.DataFrame, T: pd.DatetimeIndex) -> pd.DataFrame:
    v = vni.sort_values("obs_date").set_index("obs_date")["value"].astype("float64")
    ma200 = v.rolling(200, min_periods=200).mean()
    r = np.log(v / v.shift(1))
    vol20 = r.rolling(20, min_periods=20).std()
    med_prev = vol20.shift(1).expanding(min_periods=VOL_MIN_HISTORY).median()  # trung vị mở rộng đến t−1
    dd252 = v / v.rolling(252, min_periods=200).max() - 1.0
    st = pd.DataFrame(index=v.index)
    st["trend"] = np.where(ma200.isna(), None, np.where(v > ma200, "up", "down"))
    st["vol"] = np.where(med_prev.isna() | vol20.isna(), None, np.where(vol20 > med_prev, "hi", "lo"))
    st["dd"] = np.where(dd252.isna(), None, np.where(dd252 <= DD_THRESHOLD, "drawdown", "normal"))
    st = st.reindex(T)
    st.index.name = "date"
    return st


def zigzag_phases(vni: pd.DataFrame, T: pd.DatetimeIndex, thr: float = ZIGZAG) -> pd.DataFrame:
    """Giai đoạn tăng/giảm ≥ thr giữa các đỉnh/đáy xác nhận — DÙNG TOÀN MẪU (hindsight = 1), chỉ cho báo cáo hồi cứu."""
    v = vni.sort_values("obs_date").set_index("obs_date")["value"].astype("float64")
    v = v[(v.index >= T[0]) & (v.index <= T[-1])]
    x, idx = v.to_numpy(), v.index
    piv, ext, dirn = [0], 0, 0
    for i in range(1, len(x)):
        if dirn == 0:  # chưa xác định hướng: chờ biến động ≥ thr so với điểm đầu
            if x[i] >= x[0] * (1 + thr):
                dirn, ext = 1, i
            elif x[i] <= x[0] * (1 - thr):
                dirn, ext = -1, i
        elif dirn == 1:
            if x[i] > x[ext]:
                ext = i
            elif x[i] <= x[ext] * (1 - thr):
                piv.append(ext); dirn, ext = -1, i
        else:
            if x[i] < x[ext]:
                ext = i
            elif x[i] >= x[ext] * (1 + thr):
                piv.append(ext); dirn, ext = 1, i
    tail = [ext] + ([len(x) - 1] if ext != len(x) - 1 else [])
    rows = []
    pts = piv + tail
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        if a == b:
            continue
        rows.append({"start": idx[a], "end": idx[b], "phase": "tăng" if x[b] > x[a] else "giảm", "start_level": x[a],
                     "end_level": x[b], "change_pct": x[b] / x[a] - 1, "confirmed": int(b in piv), "hindsight": 1})
    return pd.DataFrame(rows)
