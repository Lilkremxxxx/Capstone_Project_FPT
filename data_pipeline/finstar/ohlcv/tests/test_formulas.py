"""Tính tay (vòng lặp Python thuần, độc lập với pandas rolling) cho từng feature tại một mã, một ngày.
Ca kiểm tra và độ dài cửa sổ lấy từ config.yaml."""
import math

import numpy as np
import pandas as pd
import pytest

from pipeline import io as pio

CFG = pio.load_config()
EMA_FEATURES = {"rsi14", "macd_h"}


def _mean(xs):
    return sum(xs) / len(xs)


def _std(xs):
    m = _mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def _ema_series(xs, alpha):
    out, y = [xs[0]], xs[0]
    for x in xs[1:]:
        y = (1 - alpha) * y + alpha * x
        out.append(y)
    return out


def hand(c, sym, date, p):
    g = c[c.stock_id == sym].reset_index(drop=True)
    i = int(np.flatnonzero(g.date == pd.Timestamp(date))[0])
    rmkt = c.groupby("date")["r"].mean()
    w = lambda col, n: [float(v) for v in g[col].iloc[i - n + 1: i + 1]]  # noqa: E731
    A = g.adj_close_pit
    ob = p["ob_window"]
    B, S, Bc, Sc = (w(k, ob) for k in ["buy_order_vol", "sell_order_vol", "buy_order_count", "sell_order_count"])
    out = {}
    out["obi5"] = _mean([(b - s) / (b + s) for b, s in zip(B, S)])
    out["szr5"] = _mean([math.log((b / bc) / (s / sc)) for b, s, bc, sc in zip(B, S, Bc, Sc)])
    hw = p["hit_window"]
    out["hit_up5"] = sum(cl >= ce for cl, ce in zip(w("close", hw), w("ceiling_price", hw)))
    out["hit_dn5"] = sum(cl <= fl for cl, fl in zip(w("close", hw), w("floor_price", hw)))
    out["ret5"] = math.log(A[i] / A[i - p["ret_short"]])
    ma_s, ma_l = _mean(w("adj_close_pit", p["ma_short"])), _mean(w("adj_close_pit", p["ma_long"]))
    sd_s = _std(w("adj_close_pit", p["ma_short"]))
    out["ma20gap"] = A[i] / ma_s - 1
    out["ma20_50"] = ma_s / ma_l - 1
    out["mom_120_20"] = math.log(A[i - p["mom_skip"]] / A[i - p["mom_long"]])
    hl = w("adj_close_pit", p["hilo_window"])
    out["dist_hi252"] = A[i] / max(hl) - 1
    out["dist_lo252"] = A[i] / min(hl) - 1
    out["gap"] = math.log(g.open[i] / g.ref_price[i])
    out["vol20"] = _std(w("r", p["vol_window"]))
    out["bbw"] = 2 * p["bb_k"] * sd_s / ma_s
    lq = p["liq_window"]
    out["logval20"] = math.log(_mean(w("matched_value", lq)))
    out["volratio"] = g.volume[i] / _mean([float(v) for v in g.volume.iloc[i - lq: i]])
    out["size"] = math.log(g.market_cap[i])
    bw = p["beta_window"]
    rb = w("r", bw)
    mb = [float(rmkt[d]) for d in g.date.iloc[i - bw + 1: i + 1]]
    mr, mm = _mean(rb), _mean(mb)
    out["beta60"] = sum((a - mr) * (b - mm) for a, b in zip(rb, mb)) / sum((b - mm) ** 2 for b in mb)
    rw = p["rs_window"]
    out["rs20"] = sum(w("r", rw)) - sum(float(rmkt[d]) for d in g.date.iloc[i - rw + 1: i + 1])
    fw = p["fnet_window"]
    out["fnet5"] = (sum(w("foreign_buy_vol", fw)) - sum(w("foreign_sell_vol", fw))) / sum(w("volume", fw))
    out["fown"] = g.foreign_owned_pct[i]
    out["fown_chg20"] = g.foreign_owned_pct[i] - g.foreign_owned_pct[i - p["fown_lag"]]
    # lớp giải trình
    rr = [float(v) for v in g.r.iloc[1: i + 1]]
    k = p["rsi_window"]
    G = _ema_series([max(x, 0) for x in rr], 1 / k)[-1]
    Lo = _ema_series([max(-x, 0) for x in rr], 1 / k)[-1]
    out["rsi14"] = 100 * G / (G + Lo)
    fast, slow, sig = p["macd"]
    aa = [float(v) for v in A.iloc[: i + 1]]
    d = [x - y for x, y in zip(_ema_series(aa, 2 / (fast + 1)), _ema_series(aa, 2 / (slow + 1)))]
    out["macd_h"] = (d[-1] - _ema_series(d[slow - 1:], 2 / (sig + 1))[-1]) / A[i]
    out["pctb"] = (A[i] - (ma_s - p["bb_k"] * sd_s)) / (2 * p["bb_k"] * sd_s)
    out["ma50gap"] = A[i] / ma_l - 1
    ew = p["explain_window"]
    re, ve = w("r", ew), w("volume", ew)
    obv_terms = []
    for x, v in zip(re, ve):
        if x > 0:
            sign = 1
        elif x < 0:
            sign = -1
        else:
            sign = 0
        obv_terms.append(sign * v)
    out["obv20"] = sum(obv_terms) / sum(ve)
    out["fnet20"] = (sum(w("foreign_buy_vol", ew)) - sum(w("foreign_sell_vol", ew))) / sum(ve)
    out["rng20"] = _mean([math.log(h / lo) for h, lo in zip(w("high", ew), w("low", ew))])
    out["downvol20"] = math.sqrt(_mean([min(x, 0) ** 2 for x in re]))
    out["ret1"] = g.r[i]
    out["ret20"] = math.log(A[i] / A[i - p["ret_mid"]])
    out["ret60"] = math.log(A[i] / A[i - p["ret_long"]])
    out["obc5"] = _mean([(b - s) / (b + s) for b, s in zip(Bc, Sc)])
    return out


@pytest.mark.parametrize("sym,date", [tuple(x) for x in CFG["checks"]["formula_cases"]])
def test_feature_formulas(built, cfg, sym, date):
    from pipeline.features import EXPLAIN_FEATURES, MODEL_FEATURES
    c, f, e = built["clean"], built["feat"], built["explain"]
    expect = hand(c, sym, date, cfg["features"])
    assert set(expect) == set(MODEL_FEATURES + EXPLAIN_FEATURES)
    row = (f.stock_id == sym) & (f.date == pd.Timestamp(date))
    got = {**f.loc[row].iloc[0].to_dict(), **e.loc[row].iloc[0].to_dict()}
    # EMA phụ thuộc toàn bộ lịch sử; bản tay không mô phỏng cách pandas bỏ qua NaN -> chỉ so khi lịch sử liền mạch
    gaps = c[(c.stock_id == sym) & (c.date <= date)].r.iloc[1:].isna().any()
    ck = cfg["checks"]
    bad = {k: (float(got[k]), float(v)) for k, v in expect.items()
           if not (gaps and k in EMA_FEATURES)
           and not math.isclose(float(got[k]), float(v), rel_tol=ck["formula_rtol"], abs_tol=ck["formula_atol"])}
    assert not bad, bad


def test_warmup_masks(built):
    """m_hilo / m_mom đúng định nghĩa: bật khi feature gốc NaN, và không nằm trong 21 đặc trưng mô hình."""
    from pipeline.features import MODEL_FEATURES
    f = built["feat"]
    assert "m_hilo" not in MODEL_FEATURES and "m_mom" not in MODEL_FEATURES
    hilo_nan = f[["dist_hi252", "dist_lo252"]].isna().any(axis=1).astype(int)
    assert (f["m_hilo"].to_numpy() == hilo_nan.to_numpy()).all()
    assert (f["m_mom"].to_numpy() == f["mom_120_20"].isna().astype(int).to_numpy()).all()
    assert f["m_hilo"].isin([0, 1]).all() and f["m_mom"].isin([0, 1]).all()
