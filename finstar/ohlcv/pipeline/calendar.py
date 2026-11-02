"""Lịch phiên giao dịch và gán thời điểm công bố về phiên hiệu lực.

Quy tắc: thời điểm (giờ Việt Nam) rơi vào ngày giao dịch và ≤ session_cutoff -> chính phiên đó;
sau giờ cắt, hoặc ngày nghỉ -> phiên giao dịch kế tiếp. Chuỗi chỉ có ngày (không giờ) được hiểu là 00:00,
tức thuộc phiên của chính ngày đó nếu là ngày giao dịch.
"""
import numpy as np
import pandas as pd


class SessionCalendar:
    def __init__(self, sessions, timezone, cutoff):
        self.sessions = pd.DatetimeIndex(sorted(pd.to_datetime(pd.Index(sessions).unique()))).normalize()
        self.tz = timezone
        self.cutoff = pd.Timestamp(cutoff).time()

    @classmethod
    def from_frame(cls, df, cfg, date_col="date"):
        p = cfg["phase2"]
        return cls(df[date_col], p["timezone"], p["session_cutoff"])

    def _local(self, ts):
        ts = pd.Timestamp(ts)
        return ts.tz_localize(self.tz) if ts.tzinfo is None else ts.tz_convert(self.tz)

    def map_to_session(self, ts):
        """Trả về pd.Timestamp của phiên hiệu lực, hoặc NaT nếu vượt quá lịch hiện có."""
        t = self._local(ts)
        day = pd.Timestamp(t.date())
        i = self.sessions.searchsorted(day)
        is_session = i < len(self.sessions) and self.sessions[i] == day
        if is_session and t.time() > self.cutoff:
            i += 1
        return self.sessions[i] if i < len(self.sessions) else pd.NaT

    def map_many(self, values):
        return pd.Series([self.map_to_session(v) for v in values], dtype="datetime64[ns]")

    def index_of(self, session):
        i = self.sessions.searchsorted(pd.Timestamp(session))
        if i >= len(self.sessions) or self.sessions[i] != pd.Timestamp(session):
            raise KeyError(f"{session} không phải phiên giao dịch")
        return int(i)

    def offset(self, session, k):
        i = self.index_of(session) + k
        return self.sessions[i] if 0 <= i < len(self.sessions) else pd.NaT

    def __len__(self):
        return len(self.sessions)

    def as_array(self):
        return np.asarray(self.sessions)
