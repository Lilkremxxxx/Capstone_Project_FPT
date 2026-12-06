"""Shared paths, loaders and number formatting for ground truth v6."""
import json
import math
import os
import re

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# GT_SNAPSHOT=snapshot_20261021_news_v2_3 -> News V2.3 (scripts/00b_snapshot_news_v2_3.py); default = DB export of 2026-10-17
SNAP = os.path.join(ROOT, "data", os.environ.get("GT_SNAPSHOT", "snapshot_20261017"))
# GT_WORK=work_news_v2_3 keeps a rebuild on another snapshot from overwriting data/work (v7)
WORK = os.path.join(ROOT, "data", os.environ.get("GT_WORK", "work"))
TZ = "Asia/Ho_Chi_Minh"
NEWS_WINDOW_SESSIONS = 5  # sessions t-4 .. t, same length as the label horizon


def snap(table, columns=None):
    return pd.read_parquet(os.path.join(SNAP, f"{table}.parquet"), columns=columns)


def work(name):
    return pd.read_parquet(os.path.join(WORK, f"{name}.parquet"))


def calendar():
    """Trading sessions (sorted unique ohlcv_daily dates) as a DatetimeIndex."""
    d = pd.to_datetime(snap("ohlcv_daily", ["date"])["date"]).drop_duplicates().sort_values()
    return pd.DatetimeIndex(d.values)


# MD&A quotes that carry no business content (GT v12, quality audit 22/10): "no explanation provided", textbook risk
# definitions, approval / presentation formulas, related-party and comparative-figure notes, activity descriptions
BOILERPLATE_MDA = re.compile(
    r"không có (văn bản|thông tin|giải trình)|văn bản giải trình.{0,40}không có|giải trình ngắn gọn.{0,40}không|"
    r"không cung cấp giải trình|trích xuất trực tiếp|là rủi ro (mà|do)|rủi ro thanh khoản (phát sinh|bao gồm)|"
    r"chúng tôi phê duyệt|trình bày báo cáo này|đệ trình|trân trọng|chịu trách nhiệm lập|bên liên quan|"
    r"không có sự kiện trọng yếu|số liệu so sánh|không (bị|chịu) ảnh hưởng bởi|hoạt động chính của công ty là|"
    r"có nghĩa vụ|đã được ban tổng giám đốc phê|sử dụng các công cụ tài chính|mức độ tập trung rủi ro", re.I)

LABEL_KNOWN_AFTER = 6  # a past event at session e has a known 5-session reaction from session e+6 on


def expanding_z(df, col, by="ticker", min_periods=60):
    """Leak-free salience: z-score of x_t against the ticker's own PAST values (t-1 and earlier).

    df must be sorted by (by, date). Returns NaN until min_periods past values exist.
    """
    g = df.groupby(by, sort=False)[col]
    mean = g.transform(lambda s: s.shift(1).expanding(min_periods).mean())
    std = g.transform(lambda s: s.shift(1).expanding(min_periods).std())
    return (df[col] - mean) / std.where(std > 0)


def fact(modality, metric, value, unit, period, source_span, phrase_vi, salience, direction=None):
    """One explanation fact. direction: '+' usually bullish for relative performance, '-' bearish, None context."""
    return {"modality": modality, "metric": metric, "value": None if value is None else float(value), "unit": unit,
            "period": period, "source_span": source_span, "phrase_vi": phrase_vi,
            "salience": None if salience is None or salience != salience else round(float(salience), 3),
            "direction": direction}


def to_json(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"), default=str)


def _group(int_part):
    s = f"{int_part:,}"
    return s.replace(",", ".")


def fmt_num(x, decimals=0):
    """Vietnamese style: '.' for thousands, ',' for decimals. 4507.3 -> '4.507,3' (decimals=1)."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        raise ValueError("fmt_num got a missing value; drop the sentence instead")
    neg = x < 0
    s = f"{abs(x):.{decimals}f}"
    int_part, _, frac = s.partition(".")
    out = _group(int(int_part)) + ("," + frac if frac else "")
    return ("-" if neg else "") + out


def fmt_pct(x, decimals=1, signed=True):
    """x is already in percent units (12.5 -> '+12,5%')."""
    s = fmt_num(x, decimals)
    return (("+" if signed and x > 0 else "") + s) + "%"


def fmt_ty(vnd, decimals=0):
    """VND -> 'N tỷ' (billions)."""
    return fmt_num(vnd / 1e9, decimals) + " tỷ"


def fmt_price_k(vnd):
    """VND price -> thousands with 2 decimals: 48100 -> '48,10 nghìn đồng'."""
    return fmt_num(vnd / 1000, 2) + " nghìn đồng"
