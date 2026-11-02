"""Làm sạch chuỗi và gán ngày khả dụng (avail_date) theo quy tắc mục 4.

avail_date = ngày dương lịch VN đầu tiên mà quan sát được phép dùng. Phiên t dùng quan sát nếu avail_date <= t.
  - US (dxy, brent, spx, vix, us10y, FRED):   avail = d + 1 ngày   (tức d < t)
  - usdvnd_sbv:                               avail = d + fx_lag_sessions ngày; nếu dấu thời gian đăng thật
                                              muộn hơn giờ mở cửa thì lùi sang ngày kế tiếp
  - vnindex:                                  avail = d            (d <= t, đóng cửa phiên t)
  - xăng dầu:                                 avail = period + 1 ngày (công bố ~15:00, sau đóng cửa)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

VN_TZ = "Asia/Ho_Chi_Minh"
DAY = pd.Timedelta(days=1)
CLEAN_COLS = ["series", "obs_date", "value", "unit", "source", "source_url", "fetched_at",
              "published_at", "verified", "flag", "avail_date"]


def with_avail(df: pd.DataFrame, series: str, lag_days: int) -> pd.DataFrame:
    out = df.copy()
    out["series"] = series
    out["avail_date"] = out["obs_date"] + pd.Timedelta(days=lag_days)
    for c, v in (("verified", 0), ("flag", "")):
        if c not in out:
            out[c] = v
    return out


def clean_sbv(raw: pd.DataFrame, fx_lag_sessions: int, open_time: str) -> tuple[pd.DataFrame, dict]:
    """Một dòng cho mỗi thông báo (SoVanBan + NgayBanHanh); ngày quan sát = ngày áp dụng sớm nhất.

    Các bản ghi cuối tuần trên cổng SBV lặp lại thông báo của thứ Sáu nên bị gộp.
    """
    d = raw.dropna(subset=["value", "obs_date"]).sort_values(["obs_date", "item_id"]).copy()
    info = {"n_items": int(len(raw))}
    grp = d.groupby(["doc_no", "issue_date"], dropna=False, sort=False)
    info["doc_value_conflicts"] = int((grp["value"].nunique() > 1).sum())
    first = grp.head(1).copy()
    info["n_weekend_dups_dropped"] = int(len(d) - len(first))
    # Hai thông báo khác nhau cùng ngày áp dụng: giữ bản đăng sau cùng, gắn cờ
    dup_eff = first.duplicated("obs_date", keep=False)
    info["n_same_effective_date"] = int(dup_eff.sum())
    first["flag"] = np.where(dup_eff, "dup_effective_date", "")
    first = first.sort_values(["obs_date", "published_at"]).drop_duplicates("obs_date", keep="last")

    # Dấu thời gian đăng "thật": khác 00:00:00Z (bản ghi di trú từ hệ thống cũ có giờ 00:00Z)
    pub = first["published_at"]
    real = pub.notna() & ((pub.dt.hour != 0) | (pub.dt.minute != 0) | (pub.dt.second != 0))
    pub_vn = pub.dt.tz_convert(VN_TZ).dt.tz_localize(None)
    hh, mm = (int(x) for x in open_time.split(":"))
    open_dt = first["obs_date"] + pd.Timedelta(hours=hh, minutes=mm)
    late = real & (pub_vn > open_dt)
    first["avail_date"] = first["obs_date"] + pd.Timedelta(days=fx_lag_sessions)
    late_avail = pub_vn.dt.normalize() + DAY
    first.loc[late, "avail_date"] = np.maximum(first.loc[late, "avail_date"], late_avail[late])
    first.loc[late, "flag"] = (first.loc[late, "flag"] + ";published_after_open").str.strip(";")
    info.update(
        n_announcements=int(len(first)),
        n_real_stamps=int(real.sum()),
        n_real_before_open=int((real & ~late).sum()),
        n_late=int(late.sum()),
        late_dates=[str(x.date()) for x in first.loc[late, "obs_date"]],
        stamp_examples=[(str(o.date()), str(p)) for o, p in
                        zip(first.loc[real, "obs_date"].tail(5), pub_vn[real].tail(5))],
        pub_time_vn_min=str(pub_vn[real].dt.time.min()) if real.any() else None,
        pub_time_vn_max=str(pub_vn[real & (pub_vn.dt.normalize() == first["obs_date"])].dt.time.max()) if real.any() else None,
    )
    first["series"] = "usdvnd_sbv"
    first["verified"] = 0
    return first, info


def roll_candidate(dates: pd.Series) -> pd.Series:
    """Ứng viên đổi hợp đồng Brent: 3 ngày làm việc cuối tháng hoặc 2 ngày làm việc đầu tháng (ngày làm việc = thứ Hai–Sáu).

    Hợp đồng Brent gần nhất đáo hạn ngày làm việc cuối của tháng thứ hai trước tháng giao hàng, nên cửa sổ này bao quanh
    mọi ngày đáo hạn. Không dùng lịch nghỉ ICE (cửa sổ theo thứ Hai–Sáu rộng hơn hoặc bằng, không bỏ sót).
    """
    d = pd.DatetimeIndex(dates)
    m0 = d.to_period("M").to_timestamp()
    m1 = (d.to_period("M") + 1).to_timestamp()
    pos_from_start = np.busday_count(m0.values.astype("datetime64[D]"), d.values.astype("datetime64[D]"))  # 0 = ngày làm việc đầu
    to_end = np.busday_count(d.values.astype("datetime64[D]"), m1.values.astype("datetime64[D]"))          # 1 = ngày làm việc cuối
    bday = np.is_busday(d.values.astype("datetime64[D]"))
    return pd.Series(bday & ((to_end <= 3) | (pos_from_start <= 1)), index=dates.index)


BRENT_DEP_WINDOW = 21  # phiên: lợi suất roll ảnh hưởng brent_ret20/brent_vol20 tại t (20 lợi suất + t)


def brent_avail(yahoo_avail, fred_used, window: int = BRENT_DEP_WINDOW) -> np.ndarray:
    """Ngày sớm nhất dùng được chuỗi Brent tại t: không trước ngày công bố của mọi quan sát FRED đã thay
    lợi suất trong `window` phiên gần nhất. FRED công bố sau Yahoo nên d+1 là quá sớm."""
    fu = pd.Series(pd.to_datetime(pd.Series(fred_used).values))
    days = (fu - pd.Timestamp("1970-01-01")) / pd.Timedelta(days=1)  # NaN nếu ngày đó không thay
    dep = pd.to_datetime(days.rolling(window, min_periods=1).max(), unit="D", origin="unix")
    base = pd.Series(pd.to_datetime(pd.Series(yahoo_avail).values))
    return base.where(dep.isna() | (base >= dep), dep).values


def clean_brent(yahoo: pd.DataFrame, fred: pd.DataFrame, thr: float, rule: str = "v2",
                replace: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Dựng B bằng tích lũy lợi suất log Yahoo BZ=F, thay lợi suất ở ngày nghi đổi hợp đồng bằng FRED.

    Chỉ so sánh ở ngày d mà ngày quan sát trước đó của Yahoo và của FRED trùng nhau (cùng khoảng lợi suất).
    rule="v2" (vòng 2): thay khi |r_yahoo − r_fred| > thr VÀ d là ứng viên đổi hợp đồng; chênh lớn ngoài cửa sổ đó
    giữ lợi suất Yahoo, gắn cờ `spot_futures_gap`. rule="v1" (vòng 1, chỉ để so sánh): thay mọi ngày chênh > thr.
    Không dùng ngưỡng tuyệt đối để loại điểm.
    """
    y = yahoo[["obs_date", "value"] + [c for c in ("avail_date",) if c in yahoo]]
    y = y.sort_values("obs_date").reset_index(drop=True)
    f = fred[["obs_date", "value"] + [c for c in ("avail_date",) if c in fred]]
    f = f.rename(columns={"avail_date": "fred_avail"}).sort_values("obs_date").reset_index(drop=True)
    y["prev"] = y["obs_date"].shift(1)
    y["r"] = np.log(y["value"] / y["value"].shift(1))
    f["prev"] = f["obs_date"].shift(1)
    f["r_fred"] = np.log(f["value"] / f["value"].shift(1))
    m = y.merge(f[["obs_date", "prev", "r_fred"] + [c for c in ("fred_avail",) if c in f]],
                on="obs_date", how="left", suffixes=("", "_f"))
    same_span = m["prev"].notna() & (m["prev"] == m["prev_f"])
    diff = (m["r"] - m["r_fred"]).abs()
    big = same_span & (diff > thr)
    cand = roll_candidate(m["obs_date"])
    suspect = big & cand if rule == "v2" else big
    gap = big & ~suspect
    # replace=False (phương án A, mặc định): không thay bằng FRED; ngày nghi roll chỉ gắn cờ và giữ lợi suất Yahoo.
    # Lý do: thay bằng FRED làm chuỗi phụ thuộc lịch công bố FRED chưa xác minh, gây rò rỉ PIT (xem CHANGELOG_PIT).
    replaced = suspect & replace
    m["r_clean"] = np.where(replaced, m["r_fred"], m["r"])
    m.loc[0, "r_clean"] = 0.0
    m["B"] = float(m.loc[0, "value"]) * np.exp(np.cumsum(m["r_clean"]))
    m["roll_suspect"] = suspect
    m["roll_replaced"] = replaced
    m["spot_futures_gap"] = gap
    if "avail_date" in m:  # có avail của Yahoo thì tính avail của chuỗi đã thay FRED
        fred_used = pd.to_datetime(m["fred_avail"]).where(replaced) if "fred_avail" in m else pd.Series(pd.NaT, index=m.index)
        m["avail_date"] = brent_avail(m["avail_date"], fred_used)
    log = m.loc[big, ["obs_date", "r", "r_fred"]].assign(abs_diff=diff[big], roll_candidate=cand[big],
                                                         replaced=suspect[big]).reset_index(drop=True)
    keep = ["obs_date", "B", "roll_suspect", "roll_replaced", "spot_futures_gap"] + [c for c in ("avail_date",) if c in m]
    return m[keep], log
