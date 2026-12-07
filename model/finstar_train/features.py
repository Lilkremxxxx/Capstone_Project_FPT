"""Đặc trưng dạng bảng cho các baseline (T0) và T3a: rút từ OHLCV và từ 6 dữ kiện đã chọn."""
import json

import numpy as np
import pandas as pd

from . import data

LENSES = ("past", "now", "around")
MODALITIES = ("ohlcv", "market", "news", "bctc", "sector", "esg", "memory")
SIGN = {"+": 1.0, "-": -1.0}


def ohlcv_features(W):
    """W [N,60,5] = O,H,L,C,V; giá là mức tương đối so với close phiên cuối (close cuối = 0), V đã z-score."""
    o, h, l, c, v = (W[..., i] for i in range(5))
    r = np.diff(c, axis=1)
    f = {f"ret_{k}": c[:, -1] - c[:, -1 - k] for k in (1, 5, 10, 20, 59)}
    day_range = h - l
    f["vol_20"] = r[:, -20:].std(1)
    f["vol_60"] = r.std(1)
    f["range_5"] = day_range[:, -5:].mean(1)
    f["range_20"] = day_range[:, -20:].mean(1)
    f["gap_1"] = o[:, -1] - c[:, -2]
    f["dist_high"] = h.max(1) - c[:, -1]
    f["dist_low"] = c[:, -1] - l.min(1)
    f["volz_1"] = v[:, -1]
    volz_5 = v[:, -5:].mean(1)
    volz_20 = v[:, -20:].mean(1)
    f["volz_5"] = volz_5
    f["vol_trend"] = volz_5 - volz_20
    return pd.DataFrame(f)


def numeric_features(df):
    """Cùng đầu vào số mà T1 thấy: tabular(8) + mask(8) + macro(12) + đặc trưng OHLCV."""
    tab = data.array(df, "tabular_feature_vector")
    mask = data.array(df, "tabular_mask_vector")
    mac = data.array(df, "macro_tabular")
    parts = [pd.DataFrame(tab, columns=[f"tab_{i}" for i in range(8)]),
             pd.DataFrame(mask, columns=[f"tabmask_{i}" for i in range(8)]),
             pd.DataFrame(mac, columns=[f"macro_{i}" for i in range(12)]),
             ohlcv_features(data.array(df, "ohlcv_window"))]
    return pd.concat(parts, axis=1)


def fact_features(df):
    """Chiều (+/−) của các dữ kiện, có trọng số salience, tách theo lens và modality."""
    rows = []
    for s in df["selected_facts_json"]:
        r = dict.fromkeys(["n_pos", "n_neg", "n_neu", "sal_pos", "sal_neg"], 0.0)
        r.update({f"lens_{x}": 0.0 for x in LENSES})
        r.update({f"mod_{x}": 0.0 for x in MODALITIES})
        for fact in json.loads(s):
            sg = SIGN.get(fact.get("direction"), 0.0)
            sal = float(fact.get("salience") or 0.0)
            r["n_pos" if sg > 0 else "n_neg" if sg < 0 else "n_neu"] += 1
            if sg:
                r["sal_pos" if sg > 0 else "sal_neg"] += sal
                if fact.get("lens") in LENSES:
                    r[f"lens_{fact['lens']}"] += sg * sal
                if fact.get("modality") in MODALITIES:
                    r[f"mod_{fact['modality']}"] += sg * sal
        r["sal_net"] = r["sal_pos"] - r["sal_neg"]
        rows.append(r)
    return pd.DataFrame(rows)
