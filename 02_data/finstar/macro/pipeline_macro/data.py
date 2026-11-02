"""Thu thập tất cả chuỗi, làm sạch, gán avail_date và lập bảng macro_series_clean."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .clean import CLEAN_COLS, clean_brent, clean_sbv, with_avail
from .fetch import RawCache
from .sources.fred import fetch_fred
from .sources.moit import probe_moit
from .sources.moit_manual import build_petrol_series, parse_crawled, parse_dirs
from .sources.sbv import fetch_sbv_central
from .sources.vcb import read_cache as read_vcb
from .sources.vcb import to_series as vcb_series
from .sources.vnindex import fetch_vnindex
from .sources.yahoo import fetch_yahoo


def load_ohlcv(path) -> pd.DataFrame:
    df = pd.read_csv(path, sep=";", encoding="utf-8-sig",
                     usecols=["Ngay", "stock_id", "adj_close", "close", "volume", "return", "log_return",
                              "adj_high", "adj_low", "matched_value", "flag_no_trade", "ret_method", "market_cap"])
    df["date"] = pd.to_datetime(df["Ngay"])
    return df.drop(columns="Ngay")


def collect(cfg: dict, cache: RawCache, start: str, end: str) -> dict:
    """Trả dict gồm các chuỗi đã có avail_date + thông tin kiểm toán nguồn."""
    src, out, audit = cfg["sources"], {}, {}
    us_lag = 1

    sbv_raw = fetch_sbv_central(cache, src["sbv_central_rate_api"], start, end)
    sbv_raw = sbv_raw[(sbv_raw["obs_date"] >= pd.Timestamp(start)) & (sbv_raw["obs_date"] <= pd.Timestamp(end))]
    sbv, audit["sbv"] = clean_sbv(sbv_raw, cfg["fx_lag_sessions"], cfg["vn_open_time"])
    out["usdvnd_sbv"] = sbv

    fred = src["fred_csv"]
    errors = audit.setdefault("source_errors", [])

    def _opt(name, fn):
        """Chuỗi không thuộc lõi mô hình: lỗi thì ghi nhận và bỏ qua, không làm dừng cả run."""
        try:
            return fn()
        except Exception as e:  # noqa: BLE001
            errors.append({"series": name, "error": f"{type(e).__name__}: {e}"})
            return None

    def _fred(sid, unit):
        return _cut(fetch_fred(cache, fred, sid, start, unit, tag=end), end)

    out["dxy"] = with_avail(fetch_yahoo(cache, "DX-Y.NYB", start, end, "chỉ số"), "dxy", us_lag)
    out["brent_yahoo"] = with_avail(fetch_yahoo(cache, "BZ=F", start, end, "USD/thùng"), "brent", us_lag)
    out["spx"] = with_avail(fetch_yahoo(cache, "^GSPC", start, end, "điểm"), "spx", us_lag)
    out["ref_dxy_fred"] = _opt("ref_dxy_fred", lambda: with_avail(_fred("DTWEXBGS", "chỉ số"), "ref_fred_DTWEXBGS", us_lag))
    # Brent FRED là chuỗi tham chiếu (chỉ thay ở ngày nghi đổi hợp đồng). Lag 14 ngày là cận an toàn, chưa xác minh lịch EIA.
    # Lõi của clean_brent: không bọc _opt (không có cả cache lẫn mạng thì dừng rõ ràng, không dựng Brent sai)
    out["brent_fred"] = with_avail(_fred("DCOILBRENTEU", "USD/thùng"), "ref_fred_DCOILBRENTEU", cfg["fred_brent_lag_days"])
    out["ref_spx_fred"] = _opt("ref_spx_fred", lambda: with_avail(_fred("SP500", "điểm"), "ref_fred_SP500", us_lag))
    out["ref_usdvnd_yahoo"] = _opt("ref_usdvnd_yahoo", lambda: with_avail(
        fetch_yahoo(cache, "VND=X", start, end, "VND/USD"), "ref_yahoo_VND=X", us_lag))
    out["vnindex"] = with_avail(fetch_vnindex(cache, start, end), "vnindex", 0)

    if cfg["extended"]["enabled"]:
        if cfg["extended"].get("vix"):
            out["vix"] = _opt("vix", lambda: with_avail(fetch_yahoo(cache, "^VIX", start, end, "điểm"), "vix", us_lag))
            out["ref_vix_fred"] = _opt("ref_vix_fred", lambda: with_avail(_fred("VIXCLS", "điểm"), "ref_fred_VIXCLS", us_lag))
        if cfg["extended"].get("us10y"):
            out["us10y"] = _opt("us10y", lambda: with_avail(fetch_yahoo(cache, "^TNX", start, end, "%"), "us10y", us_lag))
            out["ref_us10y_fred"] = _opt("ref_us10y_fred", lambda: with_avail(_fred("DGS10", "%"), "ref_fred_DGS10", us_lag))

    # Tỷ giá Vietcombank (vòng 3): chỉ đọc cache raw/vcb/ (tải bằng `python -m pipeline_macro.sources.vcb --backfill`).
    # Bản mỗi ngày có UpdatedDate 23:00 giờ VN (sau 14:45) → chỉ dùng từ phiên sau ngày dữ liệu (d < t).
    vcb = read_vcb(cache.root / "vcb") if (cache.root / "vcb").exists() else pd.DataFrame()
    audit["vcb_raw"] = vcb
    if len(vcb) and vcb["ok"].any():
        for col, key in (("usd_sell", "usdvnd_vcb_sell"), ("usd_transfer", "usdvnd_vcb_transfer")):
            d = vcb_series(vcb, col)
            out[key] = with_avail(d[d["obs_date"] <= pd.Timestamp(end)], key, 1)

    # Xăng dầu: thông báo gốc MOIT (không dùng VietDataverse). Trang đã cache: raw/moit/ann_*.html, art_*.html (moit_crawl,
    # moit_fill) + tệp người dùng tải (manual_inputs/moit/), đọc offline.
    audit["moit"] = probe_moit(cache, src["moit_probe_url"])
    moit = pd.concat([parse_dirs(Path(cfg.get("manual_moit_dir", "manual_inputs/moit")), cache.root / "moit"),
                      parse_crawled(cache.root / "moit")], ignore_index=True)
    audit["moit_manual"] = moit
    for series, col in (("e5ron92_retail", "e5ron92"), ("do005s_retail", "do005s")):
        ms, info = build_petrol_series(moit, col)
        audit[f"moit_series_{series}"] = info
        audit[f"moit_table_{series}"] = ms
        out[series] = None
        if len(ms):
            # Chuỗi lấy thẳng từ thông báo gốc MOIT (verified = 1 theo từng dòng đọc được)
            d = pd.DataFrame({"obs_date": ms["obs_date"], "value": ms["value"], "unit": "VND/lít",
                              "source": "MOIT:thông báo điều hành giá xăng dầu", "source_url": ms["source_url"],
                              "fetched_at": ms["fetched_at"],
                              "published_at": pd.to_datetime(ms["published_vn"]).dt.tz_localize("Asia/Ho_Chi_Minh").dt.tz_convert("UTC"),
                              "delta_stated": ms["delta_stated"]})
            d = d[d["obs_date"] <= pd.Timestamp(end)]
            d = with_avail(d, series, 1)  # period_date < t
            d["verified"] = 1
            d["flag"] = np.where(ms.loc[d.index, "consistent_with_prev"] == 0, "moit;stated_change_mismatch_prev", "moit")
            out[series] = d.reset_index(drop=True)

    # Brent đã làm sạch (chỉ số B) cho bảng sạch + nhật ký roll
    rep = bool(cfg.get("brent_fred_replace", False))
    b, roll_log = clean_brent(out["brent_yahoo"], out["brent_fred"], cfg["brent_roll_threshold"], replace=rep)
    audit["brent_roll_log"] = roll_log
    audit["brent_roll_log_v1"] = clean_brent(out["brent_yahoo"], out["brent_fred"], cfg["brent_roll_threshold"], rule="v1", replace=rep)[1]
    bc = out["brent_yahoo"][["obs_date", "fetched_at"]].merge(b, on="obs_date")
    out["_brent_clean_tbl"] = pd.DataFrame({
        "series": "brent_clean", "obs_date": bc["obs_date"], "value": bc["B"], "unit": "chỉ số (USD/thùng, neo ngày đầu)",
        "source": "Yahoo:BZ=F lợi suất; FRED:DCOILBRENTEU chỉ thay khi brent_fred_replace=true (mặc định tắt)",
        "source_url": "https://finance.yahoo.com/quote/BZ=F/history ; https://fred.stlouisfed.org/series/DCOILBRENTEU",
        "fetched_at": bc["fetched_at"], "published_at": pd.NaT, "verified": 0,
        "flag": np.where(bc["roll_replaced"], "roll_suspect_replaced_by_fred",
                         np.where(bc["roll_suspect"], "roll_suspect_kept_yahoo",
                                  np.where(bc["spot_futures_gap"], "spot_futures_gap", ""))), "avail_date": bc["avail_date"]})
    out["_brent_thr"] = cfg["brent_roll_threshold"]
    return {"series": out, "audit": audit}


def _cut(df: pd.DataFrame, end: str) -> pd.DataFrame:
    return df[df["obs_date"] <= pd.Timestamp(end)].reset_index(drop=True)


SERIES_FOR_TABLE = ["usdvnd_sbv", "usdvnd_vcb_sell", "usdvnd_vcb_transfer", "dxy", "brent_yahoo", "_brent_clean_tbl", "spx", "vnindex",
                    "e5ron92_retail", "do005s_retail", "vix", "us10y",
                    "ref_dxy_fred", "brent_fred", "ref_spx_fred", "ref_usdvnd_yahoo", "ref_vix_fred", "ref_us10y_fred"]


def clean_table(series: dict) -> pd.DataFrame:
    parts = []
    for k in SERIES_FOR_TABLE:
        d = series.get(k)
        if d is None or len(d) == 0:
            continue
        d = d.copy()
        if k.startswith("ref_") or k == "brent_fred":
            d["flag"] = (d["flag"].astype(str) + ";reference_only").str.strip(";")
        parts.append(d[CLEAN_COLS])
    t = pd.concat(parts, ignore_index=True)
    t["published_at"] = pd.to_datetime(t["published_at"], utc=True)
    t["fetched_at"] = pd.to_datetime(t["fetched_at"], utc=True)
    t["verified"] = t["verified"].astype("int8")
    t["flag"] = t["flag"].fillna("").astype(str)
    return t.sort_values(["series", "obs_date"], kind="stable").reset_index(drop=True)
