"""Feature extraction module for OHLCV explanation features (SPEC v7).

Generates:
  - Numeric features prefixed with 'f_ohlcv_'
  - Explanatory facts list 'facts_ohlcv' (provenance facts with salience and direction)
Output:
  - data/work/feat_ohlcv.parquet (one row per skeleton sample)
"""
import os
import sys
import time
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import LABEL_KNOWN_AFTER, WORK, expanding_z, fact, fmt_num, fmt_pct, snap, to_json, work


def calc_streak_np(close: np.ndarray, ref: np.ndarray) -> np.ndarray:
    """Calculate consecutive up (>0) or down (<0) session streak."""
    n = len(close)
    streak = np.zeros(n, dtype=np.float64)
    for i in range(n):
        c, r = close[i], ref[i]
        if np.isnan(c) or np.isnan(r):
            streak[i] = 0.0
            continue
        if c > r:
            streak[i] = streak[i - 1] + 1.0 if i > 0 and streak[i - 1] > 0 else 1.0
        elif c < r:
            streak[i] = streak[i - 1] - 1.0 if i > 0 and streak[i - 1] < 0 else -1.0
        else:
            streak[i] = 0.0
    return streak


def calc_history_np(adj_close: np.ndarray, close: np.ndarray, dates_dmy: np.ndarray, dates_my: np.ndarray) -> dict:
    """Calculate 52-week (252 sessions) and 3-year (756 sessions) history metrics."""
    n = len(adj_close)
    hi252_price = np.zeros(n, dtype=np.float64)
    hi252_date_str = [""] * n
    lo252_price = np.zeros(n, dtype=np.float64)
    lo252_date_str = [""] * n
    dist_hi252 = np.zeros(n, dtype=np.float64)
    dist_lo252 = np.zeros(n, dtype=np.float64)
    new_hi252 = np.zeros(n, dtype=np.float64)
    new_lo252 = np.zeros(n, dtype=np.float64)

    dd_peak756 = np.zeros(n, dtype=np.float64)
    rebound_trough = np.zeros(n, dtype=np.float64)
    peak756_date_str = [""] * n
    trough756_date_str = [""] * n
    sessions_since_trough = np.zeros(n, dtype=np.float64)

    # Forward-fill prices for rolling window calculations across non-trading gaps
    adj_filled = pd.Series(adj_close).ffill().bfill().values
    close_filled = pd.Series(close).ffill().bfill().values

    for i in range(n):
        if np.isnan(adj_close[i]):
            hi252_price[i] = np.nan
            lo252_price[i] = np.nan
            dist_hi252[i] = np.nan
            dist_lo252[i] = np.nan
            new_hi252[i] = 0.0
            new_lo252[i] = 0.0
            dd_peak756[i] = np.nan
            rebound_trough[i] = np.nan
            sessions_since_trough[i] = np.nan
            continue

        # 52-week window (252 sessions)
        start252 = max(0, i - 251)
        w252 = adj_filled[start252 : i + 1]
        max_rel_idx = int(np.argmax(w252))
        min_rel_idx = int(np.argmin(w252))
        max_idx = start252 + max_rel_idx
        min_idx = start252 + min_rel_idx

        hi252_price[i] = close_filled[max_idx]
        hi252_date_str[i] = dates_dmy[max_idx]
        lo252_price[i] = close_filled[min_idx]
        lo252_date_str[i] = dates_dmy[min_idx]

        dist_hi252[i] = (adj_filled[i] / adj_filled[max_idx] - 1.0) * 100.0
        dist_lo252[i] = (adj_filled[i] / adj_filled[min_idx] - 1.0) * 100.0
        new_hi252[i] = 1.0 if max_idx == i else 0.0
        new_lo252[i] = 1.0 if min_idx == i else 0.0

        # 3-year window (756 sessions)
        start756 = max(0, i - 755)
        w756 = adj_filled[start756 : i + 1]
        p_rel = int(np.argmax(w756))
        p_idx = start756 + p_rel
        peak756_date_str[i] = dates_my[p_idx]
        peak_adj = adj_filled[p_idx]

        after_peak = adj_filled[p_idx : i + 1]
        tr_rel = int(np.argmin(after_peak))
        tr_idx = p_idx + tr_rel
        trough756_date_str[i] = dates_dmy[tr_idx]
        trough_adj = adj_filled[tr_idx]

        dd_peak756[i] = (trough_adj - peak_adj) / peak_adj * 100.0
        rebound_trough[i] = (adj_filled[i] - trough_adj) / trough_adj * 100.0
        sessions_since_trough[i] = float(i - tr_idx)

    return {
        "hi252_price": hi252_price,
        "hi252_date_str": hi252_date_str,
        "lo252_price": lo252_price,
        "lo252_date_str": lo252_date_str,
        "dist_hi252": dist_hi252,
        "dist_lo252": dist_lo252,
        "new_hi252": new_hi252,
        "new_lo252": new_lo252,
        "dd_peak756": dd_peak756,
        "rebound_trough": rebound_trough,
        "peak756_date_str": peak756_date_str,
        "trough756_date_str": trough756_date_str,
        "sessions_since_trough": sessions_since_trough,
    }


def calc_since_np(values: np.ndarray, dates_my: np.ndarray, min_sessions: int = 60):
    """O(n) monotonic stack pass to find highest/lowest since date at least min_sessions ago."""
    n = len(values)
    high_gap = np.full(n, np.nan, dtype=np.float64)
    high_date_str = [""] * n
    low_gap = np.full(n, np.nan, dtype=np.float64)
    low_date_str = [""] * n

    stack_high = []
    stack_low = []

    for i in range(n):
        v = values[i]
        if np.isnan(v):
            continue

        # Highest since: find previous element >= v
        while stack_high and stack_high[-1][1] < v:
            stack_high.pop()

        if stack_high:
            prev_idx = stack_high[-1][0]
            gap = i - prev_idx
            if gap >= min_sessions:
                high_gap[i] = float(gap)
                high_date_str[i] = dates_my[prev_idx]
        else:
            if i >= min_sessions:
                high_gap[i] = float(i)
                high_date_str[i] = dates_my[0]

        stack_high.append((i, v))

        # Lowest since: find previous element <= v
        while stack_low and stack_low[-1][1] > v:
            stack_low.pop()

        if stack_low:
            prev_idx = stack_low[-1][0]
            gap = i - prev_idx
            if gap >= min_sessions:
                low_gap[i] = float(gap)
                low_date_str[i] = dates_my[prev_idx]
        else:
            if i >= min_sessions:
                low_gap[i] = float(i)
                low_date_str[i] = dates_my[0]

        stack_low.append((i, v))

    return high_gap, high_date_str, low_gap, low_date_str


def compute(inputs: dict) -> pd.DataFrame:
    """Pure transformation computing features and facts from inputs dictionary.

    Args:
        inputs: dict with keys 'ohlcv_daily', 'features_daily', 'features_explain',
                optional 'macro_daily', and optional 'skeleton'.

    Returns:
        DataFrame with columns 'sample_id', 'f_ohlcv_*', and 'facts_ohlcv'.
    """
    ohlcv = inputs["ohlcv_daily"].copy()
    fd = inputs["features_daily"].copy()
    fe = inputs["features_explain"].copy()

    macro = inputs.get("macro_daily")
    if macro is None:
        macro = snap("macro_daily")
    else:
        macro = macro.copy()

    sk_in = inputs.get("skeleton")
    if sk_in is None:
        sk_in = work("skeleton")
    else:
        sk_in = sk_in.copy()

    ohlcv["date"] = pd.to_datetime(ohlcv["date"])
    fd["date"] = pd.to_datetime(fd["date"])
    fe["date"] = pd.to_datetime(fe["date"])
    macro["date"] = pd.to_datetime(macro["date"])
    sk_in["date"] = pd.to_datetime(sk_in["date"])

    # Ensure strictly sorted by stock_id, date
    ohlcv = ohlcv.sort_values(["stock_id", "date"]).reset_index(drop=True)
    fd = fd.sort_values(["stock_id", "date"]).reset_index(drop=True)
    fe = fe.sort_values(["stock_id", "date"]).reset_index(drop=True)

    # Pre-compute formatted date strings vectorially
    ohlcv["dmy_str"] = ohlcv["date"].dt.strftime("%d/%m/%Y")
    ohlcv["my_str"] = ohlcv["date"].dt.strftime("%m/%Y")

    # 1. Base price action metrics
    ohlcv["ret_ref"] = (ohlcv["close"] - ohlcv["ref_price"]) / ohlcv["ref_price"] * 100.0
    ohlcv["is_ceiling"] = (ohlcv["close"] == ohlcv["ceiling_price"]).astype(float)
    ohlcv["is_floor"] = (ohlcv["close"] == ohlcv["floor_price"]).astype(float)
    ohlcv["gap"] = (ohlcv["open"] - ohlcv["ref_price"]) / ohlcv["ref_price"] * 100.0

    # Leak-free expanding z-scores against ticker's own past (t-1 and earlier)
    ret_ref_z = expanding_z(ohlcv, "ret_ref", by="stock_id", min_periods=60)
    gap_z = expanding_z(ohlcv, "gap", by="stock_id", min_periods=60)
    vol20_z = expanding_z(fd, "vol20", by="stock_id", min_periods=60)
    bbw_z = expanding_z(fd, "bbw", by="stock_id", min_periods=60)

    # Simple 20-session return
    ret20_log = fe["ret20"]
    ret20_simple = (np.exp(ret20_log) - 1.0) * 100.0
    ret20_z = expanding_z(pd.DataFrame({"stock_id": fe["stock_id"], "r": ret20_simple}), "r", by="stock_id", min_periods=60)

    # MA20 vs MA50 cross within last 5 sessions
    ma20_50_sign = (fd["ma20_50"] > 0).astype(int)
    ma_diff = ma20_50_sign.groupby(fd["stock_id"]).diff()
    ma_golden = (ma_diff == 1).astype(int)
    ma_death = (ma_diff == -1).astype(int)
    ma_g5 = ma_golden.groupby(fd["stock_id"]).rolling(5, min_periods=1).max().reset_index(0, drop=True)
    ma_d5 = ma_death.groupby(fd["stock_id"]).rolling(5, min_periods=1).max().reset_index(0, drop=True)
    ma_cross5 = np.where(ma_g5 == 1, 1.0, np.where(ma_d5 == 1, -1.0, 0.0))

    # MACD histogram cross within last 3 sessions
    macd_sign = (fe["macd_h"] > 0).astype(int)
    macd_diff = macd_sign.groupby(fe["stock_id"]).diff()
    macd_up = (macd_diff == 1).astype(int)
    macd_dn = (macd_diff == -1).astype(int)
    macd_u3 = macd_up.groupby(fe["stock_id"]).rolling(3, min_periods=1).max().reset_index(0, drop=True)
    macd_d3 = macd_dn.groupby(fe["stock_id"]).rolling(3, min_periods=1).max().reset_index(0, drop=True)
    macd_cross3 = np.where(macd_u3 == 1, 1.0, np.where(macd_d3 == 1, -1.0, 0.0))

    # OBV divergence indicator
    obv_bull = (fe["obv20"] >= 0.1) & (fe["ret20"] <= -0.03)
    obv_bear = (fe["obv20"] <= -0.1) & (fe["ret20"] >= 0.03)
    obv_div = np.where(obv_bull, 1.0, np.where(obv_bear, -1.0, 0.0))

    # Bollinger width at 1-year low
    bbw_min252 = fd.groupby("stock_id")["bbw"].rolling(252, min_periods=60).min().reset_index(0, drop=True)
    bbw_is_low252 = ((fd["bbw"] <= bbw_min252 + 1e-9) & (fd["bbw"].notna())).astype(float)

    # Long horizon: 1-year and 3-year return vs VN-Index (macro_daily.vni_level)
    macro_vni = macro[["date", "vni_level"]].drop_duplicates("date").sort_values("date")
    ohlcv = ohlcv.merge(macro_vni, on="date", how="left")

    g_m = ohlcv.groupby("stock_id", sort=False)
    vni_ret_1y = (ohlcv["vni_level"] / g_m["vni_level"].shift(252) - 1.0) * 100.0
    stock_ret_1y = (ohlcv["adj_close_pit"] / g_m["adj_close_pit"].shift(252) - 1.0) * 100.0
    excess_1y = stock_ret_1y - vni_ret_1y
    date_252_str = g_m["my_str"].shift(252)

    vni_ret_3y = (ohlcv["vni_level"] / g_m["vni_level"].shift(756) - 1.0) * 100.0
    stock_ret_3y = (ohlcv["adj_close_pit"] / g_m["adj_close_pit"].shift(756) - 1.0) * 100.0
    excess_3y = stock_ret_3y - vni_ret_3y
    date_756_str = g_m["my_str"].shift(756)

    # History arrays per ticker
    n_rows = len(ohlcv)
    streak_arr = np.zeros(n_rows, dtype=np.float64)
    hi252_price_arr = np.zeros(n_rows, dtype=np.float64)
    hi252_date_str = [""] * n_rows
    lo252_price_arr = np.zeros(n_rows, dtype=np.float64)
    lo252_date_str = [""] * n_rows
    dist_hi252_arr = np.zeros(n_rows, dtype=np.float64)
    dist_lo252_arr = np.zeros(n_rows, dtype=np.float64)
    new_hi252_arr = np.zeros(n_rows, dtype=np.float64)
    new_lo252_arr = np.zeros(n_rows, dtype=np.float64)
    dd_peak756_arr = np.zeros(n_rows, dtype=np.float64)
    rebound_trough_arr = np.zeros(n_rows, dtype=np.float64)
    peak756_date_str = [""] * n_rows
    trough756_date_str = [""] * n_rows
    sessions_since_trough_arr = np.zeros(n_rows, dtype=np.float64)

    # Monotonic stack arrays
    hist_high_close_gap = np.full(n_rows, np.nan, dtype=np.float64)
    hist_high_close_date = [""] * n_rows
    hist_low_close_gap = np.full(n_rows, np.nan, dtype=np.float64)
    hist_low_close_date = [""] * n_rows

    hist_high_vol_gap = np.full(n_rows, np.nan, dtype=np.float64)
    hist_high_vol_date = [""] * n_rows
    hist_low_vol_gap = np.full(n_rows, np.nan, dtype=np.float64)
    hist_low_vol_date = [""] * n_rows

    hist_high_ret20_gap = np.full(n_rows, np.nan, dtype=np.float64)
    hist_high_ret20_date = [""] * n_rows
    hist_low_ret20_gap = np.full(n_rows, np.nan, dtype=np.float64)
    hist_low_ret20_date = [""] * n_rows

    ret20_simple_vals = ret20_simple.values
    vol_vals = ohlcv["volume"].values

    for ticker, grp in ohlcv.groupby("stock_id", sort=False):
        idxs = grp.index.values
        streak_arr[idxs] = calc_streak_np(grp["close"].values, grp["ref_price"].values)
        dmy_vals = grp["dmy_str"].values
        my_vals = grp["my_str"].values

        h_res = calc_history_np(grp["adj_close_pit"].values, grp["close"].values, dmy_vals, my_vals)
        hi252_price_arr[idxs] = h_res["hi252_price"]
        lo252_price_arr[idxs] = h_res["lo252_price"]
        dist_hi252_arr[idxs] = h_res["dist_hi252"]
        dist_lo252_arr[idxs] = h_res["dist_lo252"]
        new_hi252_arr[idxs] = h_res["new_hi252"]
        new_lo252_arr[idxs] = h_res["new_lo252"]
        dd_peak756_arr[idxs] = h_res["dd_peak756"]
        rebound_trough_arr[idxs] = h_res["rebound_trough"]
        sessions_since_trough_arr[idxs] = h_res["sessions_since_trough"]

        for k, idx in enumerate(idxs):
            hi252_date_str[idx] = h_res["hi252_date_str"][k]
            lo252_date_str[idx] = h_res["lo252_date_str"][k]
            peak756_date_str[idx] = h_res["peak756_date_str"][k]
            trough756_date_str[idx] = h_res["trough756_date_str"][k]

        # Monotonic stack for close (raw for level, adj_close_pit for comparison)
        c_hg, c_hd, c_lg, c_ld = calc_since_np(grp["adj_close_pit"].values, my_vals, min_sessions=60)
        hist_high_close_gap[idxs] = c_hg
        hist_low_close_gap[idxs] = c_lg
        for k, idx in enumerate(idxs):
            hist_high_close_date[idx] = c_hd[k]
            hist_low_close_date[idx] = c_ld[k]

        # Monotonic stack for volume
        v_hg, v_hd, v_lg, v_ld = calc_since_np(vol_vals[idxs], my_vals, min_sessions=60)
        hist_high_vol_gap[idxs] = v_hg
        hist_low_vol_gap[idxs] = v_lg
        for k, idx in enumerate(idxs):
            hist_high_vol_date[idx] = v_hd[k]
            hist_low_vol_date[idx] = v_ld[k]

        # Monotonic stack for 20-session return
        r_hg, r_hd, r_lg, r_ld = calc_since_np(ret20_simple_vals[idxs], my_vals, min_sessions=60)
        hist_high_ret20_gap[idxs] = r_hg
        hist_low_ret20_gap[idxs] = r_lg
        for k, idx in enumerate(idxs):
            hist_high_ret20_date[idx] = r_hd[k]
            hist_low_ret20_date[idx] = r_ld[k]

    # Technical Precedents:
    # Cumulative counts + merge_asof on known_from (backward direction); no rescans.
    cal = pd.DatetimeIndex(ohlcv["date"].drop_duplicates().sort_values().values)
    cal_map = {d: i for i, d in enumerate(cal)}
    cal_len = len(cal)

    sk_sub = sk_in[["ticker", "date", "excess_return_5d"]].dropna().copy()
    sk_sub["date"] = pd.to_datetime(sk_sub["date"])
    sk_cal_idx = sk_sub["date"].map(cal_map)
    sk_known_idx = sk_cal_idx + LABEL_KNOWN_AFTER
    known_dates = []
    for k in sk_known_idx:
        if pd.notna(k) and k < cal_len:
            known_dates.append(cal[k])
        else:
            known_dates.append(pd.NaT)
    sk_sub["known_date"] = known_dates
    sk_sub = sk_sub.dropna(subset=["known_date"])
    sk_sub = sk_sub.rename(columns={"ticker": "stock_id"})

    setup_defs = [
        ("rsi_ob", fe["rsi14"] >= 70.0, "RSI vượt 70"),
        ("rsi_os", fe["rsi14"] <= 30.0, "RSI dưới 30"),
        ("new_hi252", pd.Series(new_hi252_arr == 1.0, index=ohlcv.index), "đạt đỉnh 52 tuần"),
        ("new_lo252", pd.Series(new_lo252_arr == 1.0, index=ohlcv.index), "chạm đáy 52 tuần"),
        ("vol_spike3x", fd["volratio"] >= 3.0, "khối lượng gấp 3 lần bình quân 20 phiên"),
        ("limit_hit_up5", fd["hit_up5"] >= 2.0, ">= 2 phiên tăng trần trong 5 phiên"),
        ("limit_hit_dn5", fd["hit_dn5"] >= 2.0, ">= 2 phiên giảm sàn trong 5 phiên"),
        ("bbw_low252", bbw_is_low252 == 1.0, "dải Bollinger chạm đáy 1 năm"),
    ]

    prec_data = {}
    for code, mask, label in setup_defs:
        ev_mask = mask & ohlcv["flag_no_trade"].isin([0, np.nan]) if "flag_no_trade" in ohlcv else mask
        ev_dates = ohlcv.loc[ev_mask, ["stock_id", "date"]].copy()
        if len(ev_dates) == 0:
            continue
        ev = ev_dates.merge(sk_sub, on=["stock_id", "date"], how="inner")
        if len(ev) == 0:
            continue
        ev = ev.sort_values(["stock_id", "known_date"]).reset_index(drop=True)
        ev["n_events"] = ev.groupby("stock_id").cumcount() + 1
        ev["beat_cnt"] = ev.groupby("stock_id")["excess_return_5d"].transform(lambda s: (s >= 1.0).cumsum())
        ev["lag_cnt"] = ev.groupby("stock_id")["excess_return_5d"].transform(lambda s: (s <= -1.0).cumsum())
        ev["med_excess"] = ev.groupby("stock_id")["excess_return_5d"].transform(lambda s: s.expanding().median())
        ev["last_date_str"] = ev["date"].dt.strftime("%m/%Y")
        ev["last_excess"] = ev["excess_return_5d"]

        ev_dedup = ev.drop_duplicates(subset=["stock_id", "known_date"], keep="last").sort_values("known_date")
        ev_cols = ["stock_id", "known_date", "n_events", "beat_cnt", "lag_cnt", "med_excess", "last_date_str", "last_excess"]

        ohlcv_sorted = ohlcv[["stock_id", "date"]].sort_values("date")
        merged = pd.merge_asof(
            ohlcv_sorted,
            ev_dedup[ev_cols],
            left_on="date",
            right_on="known_date",
            by="stock_id",
            direction="backward",
        )
        merged_indexed = merged.set_index(["stock_id", "date"])
        prec_data[code] = merged_indexed

    # Re-align precedent tables with ohlcv original index
    prec_aligned = {}
    ohlcv_idx = ohlcv.set_index(["stock_id", "date"]).index
    for code, m_df in prec_data.items():
        reindexed = m_df.reindex(ohlcv_idx)
        prec_aligned[code] = {
            "n_events": reindexed["n_events"].values,
            "beat_cnt": reindexed["beat_cnt"].values,
            "lag_cnt": reindexed["lag_cnt"].values,
            "med_excess": reindexed["med_excess"].values,
            "last_date_str": reindexed["last_date_str"].values,
            "last_excess": reindexed["last_excess"].values,
        }

    # Setup masks for precedent checks at row level
    setup_masks = {
        "rsi_ob": (fe["rsi14"] >= 70.0).values,
        "rsi_os": (fe["rsi14"] <= 30.0).values,
        "new_hi252": (new_hi252_arr == 1.0),
        "new_lo252": (new_lo252_arr == 1.0),
        "vol_spike3x": (fd["volratio"] >= 3.0).values,
        "limit_hit_up5": (fd["hit_up5"] >= 2.0).values,
        "limit_hit_dn5": (fd["hit_dn5"] >= 2.0).values,
        "bbw_low252": (bbw_is_low252 == 1.0).values,
    }
    setup_labels = {
        "rsi_ob": "RSI vượt 70",
        "rsi_os": "RSI dưới 30",
        "new_hi252": "đạt đỉnh 52 tuần",
        "new_lo252": "chạm đáy 52 tuần",
        "vol_spike3x": "khối lượng gấp 3 lần bình quân 20 phiên",
        "limit_hit_up5": ">= 2 phiên tăng trần trong 5 phiên",
        "limit_hit_dn5": ">= 2 phiên giảm sàn trong 5 phiên",
        "bbw_low252": "dải Bollinger chạm đáy 1 năm",
    }

    # Base feature columns
    ohlcv["sample_id"] = ohlcv["stock_id"] + "_" + ohlcv["date"].dt.strftime("%Y%m%d")

    ohlcv["f_ohlcv_ret_ref"] = ohlcv["ret_ref"]
    ohlcv["f_ohlcv_is_ceiling"] = ohlcv["is_ceiling"]
    ohlcv["f_ohlcv_is_floor"] = ohlcv["is_floor"]
    ohlcv["f_ohlcv_hit_up5"] = fd["hit_up5"].astype(float)
    ohlcv["f_ohlcv_hit_dn5"] = fd["hit_dn5"].astype(float)
    ohlcv["f_ohlcv_gap"] = ohlcv["gap"]
    ohlcv["f_ohlcv_streak"] = streak_arr
    ohlcv["f_ohlcv_vol20_z"] = vol20_z
    ohlcv["f_ohlcv_bbw_z"] = bbw_z
    ohlcv["f_ohlcv_volratio"] = fd["volratio"].astype(float)
    ohlcv["f_ohlcv_obv_div"] = obv_div
    ohlcv["f_ohlcv_ret20_pct"] = ret20_simple
    ohlcv["f_ohlcv_ma20gap"] = fd["ma20gap"] * 100.0
    ohlcv["f_ohlcv_ma50gap"] = fe["ma50gap"] * 100.0
    ohlcv["f_ohlcv_ma_cross5"] = ma_cross5
    ohlcv["f_ohlcv_rsi14"] = fe["rsi14"].astype(float)
    ohlcv["f_ohlcv_macd_cross3"] = macd_cross3
    ohlcv["f_ohlcv_hi252_price"] = hi252_price_arr
    ohlcv["f_ohlcv_lo252_price"] = lo252_price_arr
    ohlcv["f_ohlcv_dist_hi252"] = dist_hi252_arr
    ohlcv["f_ohlcv_dist_lo252"] = dist_lo252_arr
    ohlcv["f_ohlcv_new_hi252"] = new_hi252_arr
    ohlcv["f_ohlcv_new_lo252"] = new_lo252_arr
    ohlcv["f_ohlcv_dd_peak756"] = dd_peak756_arr
    ohlcv["f_ohlcv_rebound_trough"] = rebound_trough_arr
    ohlcv["f_ohlcv_sessions_since_trough"] = sessions_since_trough_arr

    # Wave 2 numeric features: Highest/lowest since
    ohlcv["f_ohlcv_hist_high_since_close"] = hist_high_close_gap
    ohlcv["f_ohlcv_hist_low_since_close"] = hist_low_close_gap
    ohlcv["f_ohlcv_hist_high_since_vol"] = hist_high_vol_gap
    ohlcv["f_ohlcv_hist_high_since_ret20"] = hist_high_ret20_gap
    ohlcv["f_ohlcv_hist_low_since_ret20"] = hist_low_ret20_gap

    # Wave 2 numeric features: Long horizon vs VN-Index
    ohlcv["f_ohlcv_hist_ret_1y"] = stock_ret_1y
    ohlcv["f_ohlcv_hist_vni_ret_1y"] = vni_ret_1y
    ohlcv["f_ohlcv_hist_excess_1y"] = excess_1y
    ohlcv["f_ohlcv_hist_ret_3y"] = stock_ret_3y
    ohlcv["f_ohlcv_hist_vni_ret_3y"] = vni_ret_3y
    ohlcv["f_ohlcv_hist_excess_3y"] = excess_3y

    # Wave 2 numeric features: Technical precedents
    for s_code in ["rsi_ob", "rsi_os", "new_hi252", "new_lo252", "vol_spike3x", "limit_hit_up5", "limit_hit_dn5", "bbw_low252"]:
        if s_code in prec_aligned:
            p_dict = prec_aligned[s_code]
            ohlcv[f"f_ohlcv_hist_prec_{s_code}_n"] = p_dict["n_events"].astype(float)
            ohlcv[f"f_ohlcv_hist_prec_{s_code}_beat"] = p_dict["beat_cnt"].astype(float)
            ohlcv[f"f_ohlcv_hist_prec_{s_code}_lag"] = p_dict["lag_cnt"].astype(float)
            ohlcv[f"f_ohlcv_hist_prec_{s_code}_med_excess"] = p_dict["med_excess"].astype(float)
            ohlcv[f"f_ohlcv_hist_prec_{s_code}_last_excess"] = p_dict["last_excess"].astype(float)
        else:
            ohlcv[f"f_ohlcv_hist_prec_{s_code}_n"] = np.nan
            ohlcv[f"f_ohlcv_hist_prec_{s_code}_beat"] = np.nan
            ohlcv[f"f_ohlcv_hist_prec_{s_code}_lag"] = np.nan
            ohlcv[f"f_ohlcv_hist_prec_{s_code}_med_excess"] = np.nan
            ohlcv[f"f_ohlcv_hist_prec_{s_code}_last_excess"] = np.nan

    # Fact generation (vectorized numpy arrays)
    facts_list = []
    ret_ref_vals = ohlcv["ret_ref"].values
    ret_ref_z_vals = ret_ref_z.values
    is_ceil_vals = ohlcv["is_ceiling"].values
    is_floor_vals = ohlcv["is_floor"].values
    hit_up5_vals = ohlcv["f_ohlcv_hit_up5"].values
    hit_dn5_vals = ohlcv["f_ohlcv_hit_dn5"].values
    gap_vals = ohlcv["gap"].values
    gap_z_vals = gap_z.values
    streak_vals = streak_arr
    vol20_z_vals = vol20_z.values
    bbw_z_vals = bbw_z.values
    volratio_vals = ohlcv["f_ohlcv_volratio"].values
    obv20_vals = fe["obv20"].values
    ret20_log_vals = fe["ret20"].values
    ret20_pct_vals = ret20_simple.values
    ret20_z_vals = ret20_z.values
    ma20gap_vals = ohlcv["f_ohlcv_ma20gap"].values
    ma50gap_vals = ohlcv["f_ohlcv_ma50gap"].values
    ma_cross5_vals = ma_cross5
    rsi14_vals = ohlcv["f_ohlcv_rsi14"].values
    macd_cross3_vals = macd_cross3
    raw_close_vals = ohlcv["close"].values
    vol_vals = ohlcv["volume"].values
    no_trade_vals = ohlcv["flag_no_trade"].values if "flag_no_trade" in ohlcv else np.zeros(n_rows)

    excess_1y_vals = excess_1y.values
    excess_3y_vals = excess_3y.values
    d252_str_vals = date_252_str.values
    d756_str_vals = date_756_str.values

    for i in range(n_rows):
        if no_trade_vals[i] == 1 or pd.isna(raw_close_vals[i]):
            facts_list.append("[]")
            continue

        facts = []
        ret_ref_i = ret_ref_vals[i]
        ret_ref_z_i = ret_ref_z_vals[i]
        is_ceil_i = is_ceil_vals[i]
        is_floor_i = is_floor_vals[i]
        hit_up5_i = hit_up5_vals[i]
        hit_dn5_i = hit_dn5_vals[i]
        gap_i = gap_vals[i]
        gap_z_i = gap_z_vals[i]
        streak_i = streak_vals[i]
        vol20_z_i = vol20_z_vals[i]
        bbw_z_i = bbw_z_vals[i]
        volratio_i = volratio_vals[i]
        obv20_i = obv20_vals[i]
        ret20_log_i = ret20_log_vals[i]
        ret20_pct_i = ret20_pct_vals[i]
        ret20_z_i = ret20_z_vals[i]
        ma20gap_i = ma20gap_vals[i]
        ma50gap_i = ma50gap_vals[i]
        ma_cross5_i = ma_cross5_vals[i]
        rsi14_i = rsi14_vals[i]
        macd_cross3_i = macd_cross3_vals[i]
        close_i = raw_close_vals[i]
        vol_i = vol_vals[i]

        hi252_p = hi252_price_arr[i]
        hi252_d = hi252_date_str[i]
        dist_hi_i = dist_hi252_arr[i]
        new_hi_i = new_hi252_arr[i]

        lo252_p = lo252_price_arr[i]
        lo252_d = lo252_date_str[i]
        dist_lo_i = dist_lo252_arr[i]
        new_lo_i = new_lo252_arr[i]

        dd_756 = dd_peak756_arr[i]
        reb_756 = rebound_trough_arr[i]
        peak_d = peak756_date_str[i]
        trough_d = trough756_date_str[i]

        # 1. Price action at t
        if is_ceil_i == 1.0:
            p = f"Tăng kịch trần phiên hôm nay ({int(hit_up5_i)} phiên tăng trần trong 5 phiên gần nhất)" if hit_up5_i >= 2 else "Tăng kịch trần phiên hôm nay"
            facts.append(fact("ohlcv", "ceiling_hit", hit_up5_i, "phiên", "5d", "ohlcv_daily.close", p, 3.0, "+"))
        elif is_floor_i == 1.0:
            p = f"Giảm kịch sàn phiên hôm nay ({int(hit_dn5_i)} phiên giảm sàn trong 5 phiên gần nhất)" if hit_dn5_i >= 2 else "Giảm kịch sàn phiên hôm nay"
            facts.append(fact("ohlcv", "floor_hit", hit_dn5_i, "phiên", "5d", "ohlcv_daily.close", p, 3.0, "-"))
        elif pd.notna(hit_up5_i) and hit_up5_i >= 2:
            p = f"Có {int(hit_up5_i)} phiên tăng trần trong 5 phiên gần nhất"
            facts.append(fact("ohlcv", "limit_hit_up5", hit_up5_i, "phiên", "5d", "features_daily.hit_up5", p, 2.2, "+"))
        elif pd.notna(hit_dn5_i) and hit_dn5_i >= 2:
            p = f"Có {int(hit_dn5_i)} phiên giảm sàn trong 5 phiên gần nhất"
            facts.append(fact("ohlcv", "limit_hit_dn5", hit_dn5_i, "phiên", "5d", "features_daily.hit_dn5", p, 2.2, "-"))
        elif pd.notna(ret_ref_z_i) and (abs(ret_ref_z_i) >= 1.5 or abs(ret_ref_i) >= 2.5):
            sal = float(abs(ret_ref_z_i)) if pd.notna(ret_ref_z_i) else min(3.0, abs(ret_ref_i) / 2.0)
            p = f"Giá {'tăng' if ret_ref_i > 0 else 'giảm'} {fmt_pct(abs(ret_ref_i), 1, signed=False)} so với giá tham chiếu"
            facts.append(fact("ohlcv", "ret_ref", ret_ref_i, "%", "1d", "ohlcv_daily.close", p, sal, "+" if ret_ref_i > 0 else "-"))

        if pd.notna(gap_i) and abs(gap_i) >= 1.5 and pd.notna(gap_z_i) and abs(gap_z_i) >= 1.5:
            p = f"Mở khoảng trống giá {'tăng' if gap_i > 0 else 'giảm'} {fmt_pct(abs(gap_i), 1, signed=False)} đầu phiên"
            facts.append(fact("ohlcv", "gap_open", gap_i, "%", "1d", "features_daily.gap", p, abs(gap_z_i), "+" if gap_i > 0 else "-"))

        if abs(streak_i) >= 3:
            sal = min(3.0, 1.0 + 0.3 * (abs(streak_i) - 2))
            p = f"Chuỗi {'tăng' if streak_i > 0 else 'giảm'} {int(abs(streak_i))} phiên liên tiếp"
            facts.append(fact("ohlcv", "streak", abs(streak_i), "phiên", f"{int(abs(streak_i))}d", "ohlcv_daily.close", p, sal, "+" if streak_i > 0 else "-"))

        # 2. Volatility/volume regime
        if pd.notna(vol20_z_i) and vol20_z_i >= 1.6:
            p = f"Độ biến động 20 phiên ở mức cao bất thường (z-score +{fmt_num(vol20_z_i, 1)})"
            facts.append(fact("ohlcv", "vol20_high", vol20_z_i, "z", "20d", "features_daily.vol20", p, abs(vol20_z_i), "-"))
        elif pd.notna(vol20_z_i) and vol20_z_i <= -1.6:
            p = f"Độ biến động 20 phiên thu hẹp ở mức thấp (z-score {fmt_num(vol20_z_i, 1)})"
            facts.append(fact("ohlcv", "vol20_low", vol20_z_i, "z", "20d", "features_daily.vol20", p, abs(vol20_z_i), None))

        if pd.notna(bbw_z_i) and bbw_z_i <= -1.6:
            p = f"Dải Bollinger thắt hẹp mạnh (z-score {fmt_num(bbw_z_i, 1)})"
            facts.append(fact("ohlcv", "bbw_squeeze", bbw_z_i, "z", "20d", "features_daily.bbw", p, abs(bbw_z_i), None))
        elif pd.notna(bbw_z_i) and bbw_z_i >= 1.8:
            p = f"Dải Bollinger mở rộng mạnh (z-score +{fmt_num(bbw_z_i, 1)}) theo đà biến động"
            facts.append(fact("ohlcv", "bbw_expansion", bbw_z_i, "z", "20d", "features_daily.bbw", p, abs(bbw_z_i), "+" if ret_ref_i >= 0 else "-"))

        if pd.notna(volratio_i) and volratio_i >= 1.8:
            sal = min(3.5, 1.2 + 0.8 * (volratio_i - 1.0))
            p = f"Khối lượng khớp lệnh gấp {fmt_num(volratio_i, 1)} lần trung bình 20 phiên khi giá {'tăng' if ret_ref_i >= 0 else 'giảm'}"
            facts.append(fact("ohlcv", "vol_spike", volratio_i, "x", "20d", "features_daily.volratio", p, sal, "+" if ret_ref_i >= 0 else "-"))

        if pd.notna(obv20_i) and pd.notna(ret20_log_i):
            if obv20_i >= 0.1 and ret20_log_i <= -0.03:
                p = "Phân kỳ dương giữa dòng tiền OBV và giá trong 20 phiên (dòng tiền tích lũy khi giá giảm)"
                facts.append(fact("ohlcv", "obv_bull_div", obv20_i, "score", "20d", "features_explain.obv20", p, 2.0, "+"))
            elif obv20_i <= -0.1 and ret20_log_i >= 0.03:
                p = "Phân kỳ âm giữa dòng tiền OBV và giá trong 20 phiên (dòng tiền phân phối khi giá tăng)"
                facts.append(fact("ohlcv", "obv_bear_div", obv20_i, "score", "20d", "features_explain.obv20", p, 2.0, "-"))

        # 3. Momentum/trend
        if pd.notna(ret20_pct_i) and abs(ret20_pct_i) >= 8.0 and pd.notna(ret20_z_i) and abs(ret20_z_i) >= 1.5:
            p = f"Hiệu suất 20 phiên đạt {fmt_pct(ret20_pct_i, 1)}"
            facts.append(fact("ohlcv", "ret20_momentum", ret20_pct_i, "%", "20d", "features_explain.ret20", p, abs(ret20_z_i), "+" if ret20_pct_i > 0 else "-"))

        if pd.notna(ma20gap_i) and abs(ma20gap_i) >= 4.0:
            sal = min(3.0, abs(ma20gap_i) / 4.0)
            if pd.notna(ma50gap_i) and ma20gap_i > 0 and ma50gap_i > 0:
                p = f"Giá nằm trên MA20 ({fmt_pct(ma20gap_i, 1)}) và MA50 ({fmt_pct(ma50gap_i, 1)})"
            elif pd.notna(ma50gap_i) and ma20gap_i < 0 and ma50gap_i < 0:
                p = f"Giá nằm dưới MA20 ({fmt_pct(ma20gap_i, 1)}) và MA50 ({fmt_pct(ma50gap_i, 1)})"
            else:
                p = f"Giá {'cao hơn' if ma20gap_i > 0 else 'thấp hơn'} MA20 {fmt_pct(ma20gap_i, 1)}"
            facts.append(fact("ohlcv", "ma_gap", ma20gap_i, "%", "20d", "features_daily.ma20gap", p, sal, "+" if ma20gap_i > 0 else "-"))

        if ma_cross5_i == 1.0:
            p = "Đường MA20 cắt lên trên MA50 trong 5 phiên gần nhất (Golden Cross)"
            facts.append(fact("ohlcv", "ma_golden_cross", 1.0, None, "5d", "features_daily.ma20_50", p, 2.2, "+"))
        elif ma_cross5_i == -1.0:
            p = "Đường MA20 cắt xuống dưới MA50 trong 5 phiên gần nhất (Death Cross)"
            facts.append(fact("ohlcv", "ma_death_cross", -1.0, None, "5d", "features_daily.ma20_50", p, 2.2, "-"))

        if pd.notna(rsi14_i) and rsi14_i >= 70.0:
            sal = 1.5 + (rsi14_i - 70.0) / 15.0
            p = f"Chỉ số RSI(14) chạm ngưỡng quá mua tại {fmt_num(rsi14_i, 1)}"
            facts.append(fact("ohlcv", "rsi_overbought", rsi14_i, "index", "14d", "features_explain.rsi14", p, sal, "-"))
        elif pd.notna(rsi14_i) and rsi14_i <= 30.0:
            sal = 1.5 + (30.0 - rsi14_i) / 15.0
            p = f"Chỉ số RSI(14) rơi vào vùng quá bán tại {fmt_num(rsi14_i, 1)}"
            facts.append(fact("ohlcv", "rsi_oversold", rsi14_i, "index", "14d", "features_explain.rsi14", p, sal, "+"))

        if macd_cross3_i == 1.0:
            p = "Histogram MACD chuyển sang phân kỳ dương trong 3 phiên gần nhất"
            facts.append(fact("ohlcv", "macd_cross_up", 1.0, None, "3d", "features_explain.macd_h", p, 1.8, "+"))
        elif macd_cross3_i == -1.0:
            p = "Histogram MACD chuyển sang phân kỳ âm trong 3 phiên gần nhất"
            facts.append(fact("ohlcv", "macd_cross_dn", -1.0, None, "3d", "features_explain.macd_h", p, 1.8, "-"))

        # 4. Price history (with Wave 2 phrase fix relating to current price)
        if new_hi_i == 1.0:
            p = f"Thiết lập đỉnh 52 tuần mới tại {fmt_num(close_i, 0)} đồng"
            facts.append(fact("ohlcv", "new_hi252", close_i, "VND", "252d", "ohlcv_daily.close", p, 2.5, "+"))
        elif new_lo_i == 1.0:
            p = f"Rơi về đáy 52 tuần mới tại {fmt_num(close_i, 0)} đồng"
            facts.append(fact("ohlcv", "new_lo252", close_i, "VND", "252d", "ohlcv_daily.close", p, 2.5, "-"))
        elif pd.notna(dist_hi_i) and dist_hi_i >= -3.0:
            p = f"Giá cách đỉnh 52 tuần ({fmt_num(hi252_p, 0)}, {hi252_d}) {fmt_pct(abs(dist_hi_i), 1, signed=False)}"
            facts.append(fact("ohlcv", "hi252", hi252_p, "VND", "252d", "ohlcv_daily.close", p, 2.0, "+"))
        elif pd.notna(dist_lo_i) and dist_lo_i <= 3.0:
            p = f"Giá cách đáy 52 tuần ({fmt_num(lo252_p, 0)}, {lo252_d}) {fmt_pct(abs(dist_lo_i), 1, signed=False)}"
            facts.append(fact("ohlcv", "lo252", lo252_p, "VND", "252d", "ohlcv_daily.close", p, 2.0, "-"))

        if pd.notna(dd_756) and abs(dd_756) >= 20.0 and pd.notna(reb_756) and reb_756 >= 5.0:
            sal = min(3.5, 1.5 + (reb_756 / 15.0))
            p = f"Phục hồi {fmt_pct(reb_756, 1, signed=False)} từ đáy 3 năm ({trough_d}) sau khi giảm {fmt_pct(abs(dd_756), 1, signed=False)} từ đỉnh {peak_d}"
            facts.append(fact("ohlcv", "rebound_3y_trough", reb_756, "%", "756d", "ohlcv_daily.adj_close_pit", p, sal, "+" if reb_756 >= 10.0 else None))
        elif pd.notna(dd_756) and abs(dd_756) >= 20.0 and pd.notna(reb_756) and reb_756 < 5.0 and sessions_since_trough_arr[i] <= 5:
            sal = 2.5
            p = f"Sụt giảm {fmt_pct(abs(dd_756), 1, signed=False)} từ đỉnh 3 năm ({peak_d}) về đáy {trough_d}"
            facts.append(fact("ohlcv", "dd_peak756", dd_756, "%", "756d", "ohlcv_daily.adj_close_pit", p, sal, "-"))

        # Wave 2 HISTORY Facts (prefix hist_)
        # 1. "Highest/lowest since" (at least 60 sessions ago)
        c_hg = hist_high_close_gap[i]
        c_lg = hist_low_close_gap[i]
        v_hg = hist_high_vol_gap[i]
        v_lg = hist_low_vol_gap[i]
        r_hg = hist_high_ret20_gap[i]
        r_lg = hist_low_ret20_gap[i]

        if pd.notna(c_hg) and c_hg >= 60.0:
            p = f"Giá cao nhất kể từ {hist_high_close_date[i]}"
            sal = round(min(3.5, 1.5 + (c_hg / 252.0)), 2)
            facts.append(fact("ohlcv", "hist_close_high_since", float(close_i), "VND", f"{int(c_hg)}d", "ohlcv_daily.close", p, sal, "+"))
        elif pd.notna(c_lg) and c_lg >= 60.0:
            p = f"Giá thấp nhất kể từ {hist_low_close_date[i]}"
            sal = round(min(3.5, 1.5 + (c_lg / 252.0)), 2)
            facts.append(fact("ohlcv", "hist_close_low_since", float(close_i), "VND", f"{int(c_lg)}d", "ohlcv_daily.close", p, sal, "-"))

        if pd.notna(v_hg) and v_hg >= 60.0:
            p = f"Khối lượng cao nhất kể từ {hist_high_vol_date[i]}"
            sal = round(min(3.5, 1.5 + (v_hg / 252.0)), 2)
            facts.append(fact("ohlcv", "hist_vol_high_since", float(vol_i), "CP", f"{int(v_hg)}d", "ohlcv_daily.volume", p, sal, "+"))
        elif pd.notna(v_lg) and v_lg >= 60.0:
            p = f"Khối lượng thấp nhất kể từ {hist_low_vol_date[i]}"
            sal = round(min(3.5, 1.5 + (v_lg / 252.0)), 2)
            facts.append(fact("ohlcv", "hist_vol_low_since", float(vol_i), "CP", f"{int(v_lg)}d", "ohlcv_daily.volume", p, sal, "-"))

        if pd.notna(r_hg) and r_hg >= 60.0 and pd.notna(ret20_pct_i):
            p = f"Lợi suất 20 phiên cao nhất kể từ {hist_high_ret20_date[i]}"
            sal = round(min(3.5, 1.5 + (r_hg / 252.0)), 2)
            facts.append(fact("ohlcv", "hist_ret20_high_since", float(ret20_pct_i), "%", f"{int(r_hg)}d", "features_explain.ret20", p, sal, "+"))
        elif pd.notna(r_lg) and r_lg >= 60.0 and pd.notna(ret20_pct_i):
            p = f"Lợi suất 20 phiên thấp nhất kể từ {hist_low_ret20_date[i]}"
            sal = round(min(3.5, 1.5 + (r_lg / 252.0)), 2)
            facts.append(fact("ohlcv", "hist_ret20_low_since", float(ret20_pct_i), "%", f"{int(r_lg)}d", "features_explain.ret20", p, sal, "-"))

        # 2. Technical Precedents (for setups present at t)
        for s_code, is_active in setup_masks.items():
            if not is_active[i]:
                continue
            if s_code not in prec_aligned:
                continue
            prec_dict = prec_aligned[s_code]
            n_ev = prec_dict["n_events"][i]
            if pd.isna(n_ev) or n_ev <= 0:
                continue

            n_ev = int(n_ev)
            beats = int(prec_dict["beat_cnt"][i])
            lags = int(prec_dict["lag_cnt"][i])
            med_ex = prec_dict["med_excess"][i]
            last_dt = prec_dict["last_date_str"][i]
            s_label = setup_labels[s_code]

            if beats > lags:
                txt = f"{n_ev} lần trước {s_label}, cổ phiếu vượt thị trường trong 5 phiên sau ở {beats} lần (gần nhất {last_dt})"
                dir_p = "+"
                maj_cnt = beats
            elif lags > beats:
                txt = f"{n_ev} lần trước {s_label}, cổ phiếu kém thị trường trong 5 phiên sau ở {lags} lần (gần nhất {last_dt})"
                dir_p = "-"
                maj_cnt = lags
            else:
                txt = f"{n_ev} lần trước {s_label}, cổ phiếu vượt thị trường trong 5 phiên sau ở {beats} lần (gần nhất {last_dt})"
                dir_p = None
                maj_cnt = beats

            share = maj_cnt / n_ev
            sal_p = round(min(3.2, 1.2 + abs(share - 0.5) * 2.5 + min(0.6, n_ev / 15.0)), 2)
            facts.append(fact("ohlcv", f"hist_prec_{s_code}", float(maj_cnt), "lần", f"{n_ev} lần", "skeleton.excess_return_5d", txt, sal_p, dir_p))

            if n_ev >= 3 and pd.notna(med_ex) and abs(med_ex) >= 1.0:
                med_sign = "+" if med_ex > 0 else ""
                txt_med = f"Trung vị lợi suất vượt trội 5 phiên sau khi {s_label} đạt {med_sign}{fmt_num(med_ex, 1)} điểm %"
                sal_m = round(min(3.0, 1.0 + abs(med_ex) / 4.0), 2)
                facts.append(fact("ohlcv", f"hist_prec_med_{s_code}", float(med_ex), "điểm %", "5d", "skeleton.excess_return_5d", txt_med, sal_m, "+" if med_ex > 0 else "-"))

        # 3. Long horizon (1-year and 3-year return vs VN-Index)
        ex_1y = excess_1y_vals[i]
        d_252 = d252_str_vals[i]
        if pd.notna(ex_1y) and abs(ex_1y) >= 10.0 and pd.notna(d_252) and d_252 != "":
            act = "vượt" if ex_1y >= 0 else "kém"
            p = f"Hiệu suất 1 năm kể từ {d_252} {act} VN-Index {fmt_num(abs(ex_1y), 1)} điểm %"
            sal = round(min(3.2, 1.2 + (abs(ex_1y) - 10.0) / 20.0), 2)
            facts.append(fact("ohlcv", "hist_excess_1y", float(abs(ex_1y)), "điểm %", "252d", "ohlcv_daily.adj_close_pit,macro_daily.vni_level", p, sal, "+" if ex_1y >= 0 else "-"))

        ex_3y = excess_3y_vals[i]
        d_756 = d756_str_vals[i]
        if pd.notna(ex_3y) and abs(ex_3y) >= 15.0 and pd.notna(d_756) and d_756 != "":
            act = "vượt" if ex_3y >= 0 else "kém"
            p = f"Hiệu suất 3 năm kể từ {d_756} {act} VN-Index {fmt_num(abs(ex_3y), 1)} điểm %"
            sal = round(min(3.5, 1.3 + (abs(ex_3y) - 15.0) / 30.0), 2)
            facts.append(fact("ohlcv", "hist_excess_3y", float(abs(ex_3y)), "điểm %", "756d", "ohlcv_daily.adj_close_pit,macro_daily.vni_level", p, sal, "+" if ex_3y >= 0 else "-"))

        # Cap at 8 facts per sample sorted by salience descending
        if len(facts) > 8:
            facts.sort(key=lambda f: f["salience"] if f["salience"] is not None else 0.0, reverse=True)
            facts = facts[:8]

        facts_list.append(to_json(facts))

    ohlcv["facts_ohlcv"] = facts_list

    # Align with skeleton if provided
    if "skeleton" in inputs and inputs["skeleton"] is not None:
        sk = inputs["skeleton"][["sample_id"]].copy()
        out = sk.merge(ohlcv, on="sample_id", how="left")
    else:
        out = ohlcv

    feature_cols = [c for c in out.columns if c.startswith("f_ohlcv_")]
    cols_order = ["sample_id"] + feature_cols + ["facts_ohlcv"]
    return out[cols_order]


def main():
    t0 = time.time()
    print("Loading snapshot and skeleton tables...")
    inputs = {
        "ohlcv_daily": snap("ohlcv_daily"),
        "features_daily": snap("features_daily"),
        "features_explain": snap("features_explain"),
        "macro_daily": snap("macro_daily"),
        "skeleton": work("skeleton"),
    }
    t_load = time.time()
    print(f"Loaded inputs in {t_load - t0:.2f}s")

    print("Computing OHLCV explanation features and facts...")
    df = compute(inputs)
    t_comp = time.time()
    print(f"Computed {len(df)} rows in {t_comp - t_load:.2f}s")

    out_path = os.path.join(WORK, "feat_ohlcv.parquet")
    print(f"Writing output to {out_path}...")
    df.to_parquet(out_path, index=False)
    t_end = time.time()
    print(f"Done in {t_end - t0:.2f}s! Output size: {os.path.getsize(out_path) / (1024*1024):.2f} MB")


if __name__ == "__main__":
    main()
