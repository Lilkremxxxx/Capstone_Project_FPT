"""Tỷ giá Vietcombank (VCB) — nguồn đối chiếu/nguồn thứ hai cho USD/VND (vòng 3, mục 1).

Endpoint công khai `https://www.vietcombank.com.vn/api/exchangerates?date=YYYY-MM-DD` (không xác thực; robots.txt cho phép
mọi đường dẫn). Cài đặt độc lập: chỉ dùng tài liệu mô tả nguồn của VietDataverse như bản đồ nguồn gốc, không sao chép mã.

Phản hồi: {Count, Date, UpdatedDate, Data: [{currencyCode, cash, transfer, sell, ...}]}. Mỗi ngày một bản. Bộ đọc giữ
nguyên Date/UpdatedDate để kiểm tra point-in-time và kiểm tra API có trả đúng ngày đã hỏi hay không.

  python -m pipeline_macro.sources.vcb --probe     # thăm dò 60 ngày (mục 1, bước 1)
  python -m pipeline_macro.sources.vcb --backfill  # tải các phiên còn thiếu (bước 4; ≤ 250 yêu cầu/lần, chạy tiếp từ cache)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from ..fetch import BudgetExhausted, RawCache, SourceBlocked

URL = "https://www.vietcombank.com.vn/api/exchangerates"


def fetch_day(cache: RawCache, day: pd.Timestamp) -> dict:
    body, meta = cache.get("vcb", f"fx_{day:%Y-%m-%d}", URL, params={"date": f"{day:%Y-%m-%d}"}, ext="json")
    return {"body": body, "meta": meta}


def parse_day(body: bytes, requested: pd.Timestamp, meta: dict | None = None) -> dict:
    row = {"requested": requested, "ok": False}
    try:
        # Một số phản hồi là đối tượng JSON hoàn chỉnh kèm vài byte lặp ở cuối (lỗi máy chủ): đọc đối tượng đầu tiên,
        # ghi số byte thừa vào trailing_bytes; vẫn kiểm tra đúng ngày như mọi phản hồi khác.
        text = body.decode("utf-8") if isinstance(body, bytes) else body
        j, end = json.JSONDecoder().raw_decode(text.lstrip())
        row["trailing_bytes"] = len(text.lstrip()) - end
    except Exception as e:
        row["error"] = f"không phải JSON: {e!r}"[:120]
        return row
    row["resp_date"] = pd.to_datetime(j.get("Date"), errors="coerce")
    upd = pd.to_datetime(j.get("UpdatedDate"), errors="coerce", utc=True)
    row["updated_vn"] = upd.tz_convert("Asia/Ho_Chi_Minh").tz_localize(None) if pd.notna(upd) else pd.NaT
    row["count"] = j.get("Count")
    row["fields"] = sorted(j.keys())
    usd = next((x for x in (j.get("Data") or []) if x.get("currencyCode") == "USD"), None)
    if usd:
        for k in ("cash", "transfer", "sell"):
            row[f"usd_{k}"] = pd.to_numeric(usd.get(k), errors="coerce")
        row["data_fields"] = sorted(usd.keys())
    row["same_date"] = bool(pd.notna(row["resp_date"]) and row["resp_date"].normalize() == requested.normalize())
    row["ok"] = usd is not None and row["same_date"] and pd.notna(row.get("usd_sell"))
    if meta:
        row["fetched_at"] = meta.get("fetched_at")
    return row


def read_cache(raw_dir: Path) -> pd.DataFrame:
    rows = []
    for p in sorted(x for x in raw_dir.glob("fx_*.json") if not x.name.endswith(".meta.json")):
        mp = p.with_name(p.stem + ".meta.json")
        meta = json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else {}
        rows.append(parse_day(p.read_bytes(), pd.Timestamp(p.stem[3:]), meta))
    return pd.DataFrame(rows)


def to_series(df: pd.DataFrame, col: str = "usd_sell") -> pd.DataFrame:
    """Chuỗi chuẩn (obs_date, value, ...) chỉ gồm ngày API trả đúng ngày đã hỏi. avail_date do clean.with_avail gán."""
    d = df[df["ok"]].copy()
    out = pd.DataFrame({"obs_date": d["requested"].dt.normalize(), "value": d[col].astype("float64"), "unit": "VND/USD",
                        "source": f"VCB:exchangerates:{col.replace('usd_', '')}",
                        "source_url": [f"{URL}?date={x:%Y-%m-%d}" for x in d["requested"]],
                        "fetched_at": d.get("fetched_at"),
                        "published_at": pd.to_datetime(d["updated_vn"]).dt.tz_localize("Asia/Ho_Chi_Minh").dt.tz_convert("UTC")})
    return out.sort_values("obs_date").reset_index(drop=True)


def probe_dates(cal: pd.DatetimeIndex, sbv_have: set, n: int = 60, seed: int = 20260101) -> list[pd.Timestamp]:
    """60 phiên trải đều 2019–2026: ~45 phiên đều nhau + ~15 phiên SBV thiếu (chọn ngẫu nhiên, seed cố định)."""
    c = cal[(cal >= "2019-01-02")]
    even = list(c[np.linspace(0, len(c) - 1, n - 15).round().astype(int)])
    miss = [d for d in c if d not in sbv_have and d not in even]
    rng = np.random.default_rng(seed)
    pick = list(pd.DatetimeIndex(rng.choice(np.array(miss, dtype="datetime64[ns]"), size=min(15, len(miss)), replace=False)))
    return sorted(set(even) | set(pick))


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--out", default="out_macro/")
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--backfill", action="store_true")
    a = ap.parse_args(argv)
    cfg = yaml.safe_load(Path(a.config).read_text(encoding="utf-8"))
    out = Path(a.out)
    cache = RawCache(out / "raw", cfg["http"])
    raw = pd.read_parquet(out / "macro_features_raw.parquet", columns=["date"])
    T = pd.DatetimeIndex(raw["date"])
    clean = pd.read_parquet(out / "macro_series_clean.parquet")
    sbv = set(clean.loc[clean["series"] == "usdvnd_sbv", "obs_date"])
    v = pd.read_csv(next((out / "raw" / "vnstock").glob("VNINDEX_*.csv")))
    cal = pd.DatetimeIndex(sorted(set(T) | set(pd.to_datetime(v["time"]))))
    if a.probe:
        days = probe_dates(cal, sbv)
    elif a.backfill:
        days = [d for d in cal if d >= pd.Timestamp("2019-11-01")]  # đệm 20+ phiên trước 2020
    else:
        ap.error("chọn --probe hoặc --backfill")
    stopped = None
    for d in days:
        try:
            fetch_day(cache, d)
        except (SourceBlocked, BudgetExhausted) as e:
            stopped = str(e)
            break
        except Exception as e:  # lỗi một ngày (timeout, 4xx khác): ghi, đi tiếp
            print(json.dumps({"day": str(d.date()), "error": repr(e)[:160]}, ensure_ascii=False))
    print(json.dumps({"mode": "probe" if a.probe else "backfill", "n_days": len(days), "stopped": stopped,
                      "n_requests_this_run": cache.n_requests.get("vcb", 0)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
