"""Nghiên cứu sự kiện trên dữ liệu đã làm sạch.

ar_t      = r_t − r_mkt,t                          (r = ln(1+return); r_mkt = chỉ số tạm, xem DATA_DICTIONARY)
abn_vol_t = ln(V_t / median(V_{t−W..t−1}))          (W = config.phase2.abn_vol_window)
CAR[a,b]  = Σ ar trên các phiên event+a .. event+b (event = phiên hiệu lực của thời điểm công bố)

Ví dụ:
    from pipeline.event_study import EventStudy
    es = EventStudy.from_out("out")
    es.car("FPT", "2024-07-25 16:30", (-1, 3))
"""
import os

import numpy as np
import pandas as pd

from . import io as pio
from .calendar import SessionCalendar


class EventStudy:
    def __init__(self, clean_df, cfg):
        c = clean_df.sort_values(["stock_id", "date"], kind="mergesort").reset_index(drop=True)
        w = cfg["phase2"]["abn_vol_window"]
        c["ar"] = c["r"] - c["r_mkt"]
        med = c.groupby("stock_id", sort=False)["volume"].transform(
            lambda v: v.rolling(w, min_periods=w).median().shift(1))
        c["abn_vol"] = np.log(c["volume"] / med)
        self.data = {s: g.set_index("date")[["ar", "abn_vol", "r", "r_mkt", "volume"]]
                     for s, g in c.groupby("stock_id", sort=False)}
        self.calendar = SessionCalendar.from_frame(c, cfg)

    @classmethod
    def from_out(cls, out_dir=None, cfg=None):
        cfg = cfg or pio.load_config()
        out_dir = out_dir or pio.path(cfg, "out_dir")
        return cls(pd.read_parquet(os.path.join(out_dir, "ohlcv_clean.parquet")), cfg)

    def car(self, stock_id, event_time, window):
        """CAR trên [a, b] phiên quanh phiên hiệu lực. Phiên thiếu (no_trade) không được cộng và được đếm."""
        a, b = window
        ev = self.calendar.map_to_session(event_time)
        if pd.isna(ev):
            raise ValueError(f"{event_time} nằm sau phiên cuối của dữ liệu")
        g = self.data[stock_id]
        i = self.calendar.index_of(ev)
        days = self.calendar.sessions[max(i + a, 0): i + b + 1]
        ar = g["ar"].reindex(days)
        ar_by_day = {}
        for d, v in ar.items():
            if pd.isna(v):
                ar_by_day[d.date().isoformat()] = None
            else:
                ar_by_day[d.date().isoformat()] = float(v)
        return {"stock_id": stock_id, "event_time": str(event_time), "event_session": ev.date(),
                "window": [a, b], "start": days[0].date() if len(days) else None,
                "end": days[-1].date() if len(days) else None, "n_sessions": int(len(days)),
                "n_missing": int(ar.isna().sum()), "car": float(ar.sum(min_count=1)),
                "ar": ar_by_day}

    def abn_vol(self, stock_id, session):
        v = self.data[stock_id]["abn_vol"].get(pd.Timestamp(session), np.nan)
        return float(v)


def car(stock_id, event_time, window, es=None):
    """Hàm tiện dụng theo đặc tả: car(stock_id, event_date, [a, b])."""
    return (es or EventStudy.from_out()).car(stock_id, event_time, tuple(window))
