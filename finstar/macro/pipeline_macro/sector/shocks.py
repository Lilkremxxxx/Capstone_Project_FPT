"""Lợi suất (mã, ngành, thị trường) và chuỗi cú sốc vĩ mô theo lịch phiên VN (mục 7.2–7.3).

Lợi suất mã: r_{i,t} = ln(1 + return), NaN ở dòng flag_no_trade = 1 (không forward-fill).
Cắt đuôi ở phân vị 0,5%/99,5% của mọi lợi suất mã đến ngày as_of (gộp các mã), tính lại ở từng as_of.
Lợi suất ngành = trung bình đều các mã hợp lệ, cần ≥ max(2, ⌈60% số mã⌉) mã, nếu không NaN.
Thị trường r_m = lợi suất log của VN-Index; vượt trội = ngành (hoặc mã) − r_m.

Cú sốc: L_{d(t)} = mức của driver tại quan sát mới nhất khả dụng cho phiên t (as-of theo avail_date, NaN nếu tuổi vượt
ngưỡng của nhóm). x1(t) = ln(L_{d(t)} / L_{d(t−1)}), x5(t) = ln(L_{d(t)} / L_{d(t−5)}) trên lịch phiên VN; nhiều ngày Mỹ rơi
vào một phiên VN được tích lũy hết.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..asof import asof_join
from ..clean import clean_brent

DRIVERS = ["fx", "usd", "brent", "spx"]
DRIVER_SERIES = {"fx": "usdvnd_sbv", "usd": "dxy", "brent": "brent_yahoo", "spx": "spx"}
DRIVER_NAME_VI = {"fx": "tỷ giá trung tâm USD/VND", "usd": "chỉ số USD (DXY)", "brent": "giá dầu Brent", "spx": "chỉ số S&P 500",
                  "petrol": "giá xăng E5RON92"}
DRIVER_UNIT = {"fx": "VND/USD", "usd": "điểm", "brent": "USD/thùng (chỉ số đã làm sạch)", "spx": "điểm", "petrol": "VND/lít"}
WINSOR = (0.005, 0.995)


def stock_returns(ohlcv: pd.DataFrame, T: pd.DatetimeIndex) -> pd.DataFrame:
    d = ohlcv[["date", "stock_id", "return", "flag_no_trade"]].copy()
    d.loc[d["flag_no_trade"] == 1, "return"] = np.nan
    r = np.log1p(d.pivot(index="date", columns="stock_id", values="return")).reindex(T)
    return r.sort_index(axis=1)


def market_returns(vni: pd.DataFrame, T: pd.DatetimeIndex) -> pd.Series:
    v = vni.sort_values("obs_date").set_index("obs_date")["value"]
    return np.log(v / v.shift(1)).reindex(T).rename("r_m")


def winsor_bounds(R: np.ndarray, upto: int) -> tuple[float, float]:
    """Phân vị trên mọi lợi suất mã hữu hạn ở các phiên 0..upto (gộp)."""
    v = R[: upto + 1].ravel()
    v = v[np.isfinite(v)]
    lo, hi = np.quantile(v, WINSOR)
    return float(lo), float(hi)


def sector_matrix(Rc: np.ndarray, tickers: list[str], smap: pd.DataFrame) -> tuple[np.ndarray, list[str]]:
    sec_of = dict(zip(smap["stock_id"], smap["sector"]))
    sectors = sorted(set(sec_of[t] for t in tickers))
    out = np.full((Rc.shape[0], len(sectors)), np.nan)
    for j, s in enumerate(sectors):
        cols = [k for k, t in enumerate(tickers) if sec_of[t] == s]
        sub = Rc[:, cols]
        cnt = np.isfinite(sub).sum(axis=1)
        need = max(2, int(np.ceil(0.6 * len(cols))))
        with np.errstate(invalid="ignore"):
            m = np.nanmean(np.where(np.isfinite(sub), sub, np.nan), axis=1) if len(cols) else np.nan
        out[:, j] = np.where(cnt >= need, m, np.nan)
    return out, sectors


def forward_sum(y: np.ndarray, h: int = 5) -> np.ndarray:
    """F(t) = Σ_{k=1..h} y_{t+k}; NaN nếu thiếu bất kỳ phiên nào hoặc vượt cuối mảng."""
    df = pd.DataFrame(y.reshape(len(y), -1))
    out = df.rolling(h, min_periods=h).sum().shift(-h).to_numpy()  # min_periods = h: thiếu một phiên → NaN
    return out.reshape(y.shape)


def prepared_returns(R: pd.DataFrame, r_m: pd.Series, smap: pd.DataFrame, upto: int) -> dict:
    """Ma trận lợi suất đã cắt đuôi theo as_of (vị trí `upto` trên lịch T), cắt tại upto. Không dùng dữ liệu sau upto."""
    Rn = R.to_numpy(dtype="float64")[: upto + 1]
    lo, hi = winsor_bounds(Rn, upto)
    Rc = np.clip(Rn, lo, hi)  # NaN giữ nguyên
    rm = r_m.to_numpy(dtype="float64")[: upto + 1]
    tickers = list(R.columns)
    S, sectors = sector_matrix(Rc, tickers, smap)
    return {"bounds": (lo, hi), "tickers": tickers, "sectors": sectors,
            "sector_raw": S, "sector_excess": S - rm[:, None], "ticker_raw": Rc, "ticker_excess": Rc - rm[:, None]}


def driver_levels(series: dict, cal: pd.DatetimeIndex, max_age: dict, brent_thr: float) -> pd.DataFrame:
    """Mức L_{d(t)} của từng driver trên lịch `cal` (as-of theo avail_date, mặt nạ theo ngưỡng tuổi) + ngày d(t), tuổi."""
    out = pd.DataFrame(index=cal)
    for d, key in DRIVER_SERIES.items():
        if d == "fx":  # cùng nguồn fx với feature lõi (SBV mặc định, VCB nếu đạt điều kiện vòng 3)
            key = series.get("_fx_key", key)
        s = series[key][["obs_date", "avail_date", "value"]].sort_values("obs_date").drop_duplicates("obs_date", keep="last")
        if d == "brent":
            b, _ = clean_brent(series["brent_yahoo"], series["brent_fred"], brent_thr)
            s = b[["obs_date", "avail_date", "B"]].rename(columns={"B": "value"})  # avail đã gồm độ trễ FRED
        j = asof_join(cal, s, ["value"], max_age[d])
        out[d] = j["value"].astype("float64")
        out[f"{d}_obs_date"] = j["obs_date"]
        out[f"{d}_age"] = j["age_days"]
    return out


def shocks(levels: pd.DataFrame) -> dict[str, pd.DataFrame]:
    res = {}
    for d in DRIVERS:
        L = levels[d]
        res[d] = pd.DataFrame({"x1": np.log(L / L.shift(1)), "x5": np.log(L / L.shift(5)), "level": L,
                               "obs_date": levels[f"{d}_obs_date"], "age": levels[f"{d}_age"]})
    return res
