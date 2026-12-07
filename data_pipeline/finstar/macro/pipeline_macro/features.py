"""16 feature lõi (mục 5): tính trên lịch quan sát của chính chuỗi, sau đó as-of join vào lịch phiên VN."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .asof import asof_join
from .clean import clean_brent

GROUP_FEATURES = {
    "fx": ["fx_ret5", "fx_ret20"],
    "usd": ["usd_ret5", "usd_ret20", "usd_vol20"],
    "brent": ["brent_ret5", "brent_ret20", "brent_vol20"],
    "petrol": ["petrol_chg_last", "petrol_age"],
    "spx": ["spx_ret1", "spx_ret5"],
    "vni": ["vni_ret5", "vni_ret20", "vni_vol20", "vni_dd252"],
}
EXT_GROUP_FEATURES = {"vix": ["vix_chg5"], "us10y": ["us10y_chg20"]}
GROUPS = list(GROUP_FEATURES)
FEATURES = [f for g in GROUPS for f in GROUP_FEATURES[g]]
FEATURE_GROUP = {f: g for g, fs in {**GROUP_FEATURES, **EXT_GROUP_FEATURES}.items() for f in fs}
assert len(FEATURES) == 16


def _lr(d: pd.DataFrame, col: str, k: int) -> pd.Series:
    x = d[col]
    return np.log(x / x.shift(k))


def lr_sessions(d: pd.DataFrame, col: str, k: int, cal: pd.DatetimeIndex | None) -> pd.Series:
    """ln(F_d / F_{d−k}) với d−k = phiên VN thứ k trước d, tra đúng ngày (không điền).

    Dùng cho tỷ giá SBV: NHNN công bố mọi ngày làm việc, nhưng cổng SBV thiếu nhiều bản ghi (tuần cuối tháng,
    12/2024–06/2025), nên "k bản ghi trước" không còn là "k ngày làm việc trước". Nếu ngày d−k thiếu → NaN.
    """
    if cal is None:
        return _lr(d, col, k)
    pos = cal.searchsorted(d["obs_date"].values, side="right") - 1
    ok = pos - k >= 0
    target = pd.DatetimeIndex(np.where(ok, cal.values[np.clip(pos - k, 0, None)], np.datetime64("NaT")))
    prev = d.set_index("obs_date")[col].reindex(target).values
    return pd.Series(np.log(d[col].values / prev), index=d.index)


def _vol(d: pd.DataFrame, col: str, n: int = 20) -> pd.Series:
    x = d[col]
    return np.log(x / x.shift(1)).rolling(n, min_periods=n).std()


def _prep(df: pd.DataFrame | None) -> pd.DataFrame | None:
    if df is None or len(df) == 0:
        return None
    d = df.dropna(subset=["value"]).sort_values("obs_date").drop_duplicates("obs_date", keep="last")
    return d.reset_index(drop=True)


def group_tables(inp: dict, ext: bool = False) -> dict[str, pd.DataFrame | None]:
    """Mỗi nhóm -> bảng (obs_date, avail_date, feature...) trên lịch của chuỗi nguồn."""
    out: dict[str, pd.DataFrame | None] = {}
    cal = inp.get("_vn_calendar")

    # Nguồn fx: một chuỗi duy nhất cho fx_ret5/fx_ret20 (mặc định SBV; VCB khi đạt mọi điều kiện vòng 3) — không trộn mức
    d = _prep(inp.get(inp.get("_fx_key", "usdvnd_sbv")))
    if d is not None:
        d = d.assign(fx_ret5=lr_sessions(d, "value", 5, cal), fx_ret20=lr_sessions(d, "value", 20, cal))
    out["fx"] = d

    d = _prep(inp.get("dxy"))
    if d is not None:
        d = d.assign(usd_ret5=_lr(d, "value", 5), usd_ret20=_lr(d, "value", 20), usd_vol20=_vol(d, "value"))
    out["usd"] = d

    y, f = _prep(inp.get("brent_yahoo")), _prep(inp.get("brent_fred"))
    if y is not None and f is not None:
        d, _ = clean_brent(y, f, inp["_brent_thr"])
        d = d.assign(brent_ret5=_lr(d, "B", 5), brent_ret20=_lr(d, "B", 20), brent_vol20=_vol(d, "B"))
        out["brent"] = d
    else:
        out["brent"] = None

    d = _prep(inp.get("e5ron92_retail"))
    if d is not None:
        # P_prev = giá kỳ ngay trước. Ưu tiên mức tăng/giảm ghi trong chính thông báo gốc (đúng kể cả khi chuỗi thiếu kỳ);
        # nếu không có thì dùng kỳ liền trước trong chuỗi.
        prev = d["value"].shift(1)
        if "delta_stated" in d:
            prev = (d["value"] - d["delta_stated"]).where(d["delta_stated"].notna(), prev)
        d = d.assign(petrol_chg_last=np.log(d["value"] / prev), petrol_age=np.nan)
    out["petrol"] = d

    d = _prep(inp.get("spx"))
    if d is not None:
        d = d.assign(spx_ret1=_lr(d, "value", 1), spx_ret5=_lr(d, "value", 5))
    out["spx"] = d

    d = _prep(inp.get("vnindex"))
    if d is not None:
        v = d["value"]
        d = d.assign(vni_ret5=_lr(d, "value", 5), vni_ret20=_lr(d, "value", 20), vni_vol20=_vol(d, "value"),
                     vni_dd252=v / v.rolling(252, min_periods=200).max() - 1.0)
    out["vni"] = d

    if ext:
        d = _prep(inp.get("vix"))
        out["vix"] = None if d is None else d.assign(vix_chg5=_lr(d, "value", 5))
        d = _prep(inp.get("us10y"))
        out["us10y"] = None if d is None else d.assign(us10y_chg20=d["value"] - d["value"].shift(20))
    return out


def compute_features(inp: dict, T, max_age: dict, ext: bool = False) -> pd.DataFrame:
    """Bảng feature thô tại lịch phiên T: feature, <nhóm>_age_days, m_<nhóm>, <nhóm>_obs_date."""
    T = pd.DatetimeIndex(T)
    tabs = group_tables(inp, ext)
    groups = {**GROUP_FEATURES, **(EXT_GROUP_FEATURES if ext else {})}
    parts = []
    for g, feats in groups.items():
        j = asof_join(T, tabs.get(g), feats, max_age[g])
        if g == "petrol":
            j["petrol_age"] = j["age_days"].where(j["mask"] == 0)
        parts.append(j[feats].astype("float32"))
        parts.append(pd.DataFrame({f"{g}_age_days": j["age_days"].astype("float32"),
                                   f"m_{g}": j["mask"].astype("int8"),
                                   f"{g}_obs_date": j["obs_date"]}, index=T))
    out = pd.concat(parts, axis=1)
    out.index.name = "date"
    return out


def feature_columns(ext: bool = False) -> list[str]:
    if ext:
        ext_features = []
        for fs in EXT_GROUP_FEATURES.values():
            for f in fs:
                ext_features.append(f)
        return FEATURES + ext_features
    else:
        return FEATURES + []
