"""Chẩn đoán và bổ sung lỗ hổng tỷ giá trung tâm SBV (vòng 2, mục 1).

  python -m pipeline_macro.sbv_backfill --diagnose-cache        # chỉ đọc raw/sbv/, không gọi mạng
  python -m pipeline_macro.sbv_backfill --probe                 # vài truy vấn chẩn đoán (≤ 10 yêu cầu)
  python -m pipeline_macro.sbv_backfill --backfill [--mode M]   # tải các tuần còn thiếu

Mọi phản hồi lưu trong raw/sbv/ (probe_*.json, week_*.json). Giãn cách, trần yêu cầu, cooldown và dừng khi 403/429
do RawCache đảm nhiệm (config.yaml: http.polite.sbv).
"""
from __future__ import annotations

import argparse
import glob
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import yaml

from .fetch import BudgetExhausted, RawCache, SourceBlocked

VN_TZ = "Asia/Ho_Chi_Minh"


def _fields(it: dict) -> dict:
    return {c["name"]: c.get("contentFieldValue", {}).get("data") for c in it.get("contentFields", [])}


def _eff_date(it: dict):
    e = _fields(it).get("NgayBatDau")
    return None if not e else pd.Timestamp(e).tz_convert(VN_TZ).tz_localize(None).normalize()


def cache_diagnosis(raw_dir: Path) -> pd.DataFrame:
    """Mỗi yêu cầu đã lưu: cửa sổ đã hỏi, số bản ghi, totalCount/lastPage, bản ghi sớm nhất/muộn nhất."""
    rows = []
    for p in sorted(glob.glob(str(raw_dir / "*.json"))):
        if p.endswith(".meta.json") or Path(p).name.startswith("_"):
            continue
        mp = Path(p[:-5] + ".meta.json")
        if not mp.exists():
            continue
        meta = json.loads(mp.read_text(encoding="utf-8"))
        j = json.loads(Path(p).read_text(encoding="utf-8"))
        its = j.get("items", [])
        pub = sorted(i.get("datePublished") or "" for i in its)
        eff = sorted(d for d in (_eff_date(i) for i in its) if d is not None)
        rows.append({"file": Path(p).name, "filter": meta.get("params", {}).get("filter", ""),
                     "pageSize": meta.get("params", {}).get("pageSize"), "n_items": len(its),
                     "totalCount": j.get("totalCount"), "lastPage": j.get("lastPage"),
                     "pub_first": pub[0][:19] if pub else None, "pub_last": pub[-1][:19] if pub else None,
                     "eff_first": str(eff[0].date()) if eff else None, "eff_last": str(eff[-1].date()) if eff else None})
    return pd.DataFrame(rows)


def _q(cache: RawCache, api: str, key: str, params: dict):
    body, meta = cache.get("sbv", key, api, params=params, headers={"Accept": "application/json"}, ext="json")
    return json.loads(body), meta


def probe(cache: RawCache, api: str) -> list[dict]:
    """Truy vấn chẩn đoán cho một tuần thiếu điển hình (28–31/10/2024) và cho lỗ hổng dài 12/2024–06/2025."""
    sel = "id,title,datePublished,dateCreated,dateModified,contentFields,friendlyUrlPath,structuredContentFolderId"
    qs = [
        ("probe_week_pub_20241026_20241102", {"filter": "datePublished ge 2024-10-26T00:00:00Z and datePublished lt 2024-11-02T00:00:00Z"}),
        ("probe_week_created_20241026_20241102", {"filter": "dateCreated ge 2024-10-26T00:00:00Z and dateCreated lt 2024-11-02T00:00:00Z"}),
        ("probe_title_28-10-2024", {"filter": "title eq '28/10/2024'"}),
        ("probe_week_pub_20241224_20250108", {"filter": "datePublished ge 2024-12-24T00:00:00Z and datePublished lt 2025-01-08T00:00:00Z"}),
        ("probe_title_02-01-2025", {"filter": "title eq '02/01/2025'"}),
        ("probe_nofilter_pub_asc", {"sort": "datePublished:asc"}),
        ("probe_nofilter_pub_desc", {"sort": "datePublished:desc"}),
    ]
    out = []
    for key, extra in qs:
        params = {"pageSize": 50, "page": 1, "fields": sel, **extra}
        params.setdefault("sort", "datePublished:asc")
        try:
            j, _ = _q(cache, api, key, params)
        except (SourceBlocked, BudgetExhausted) as e:
            out.append({"key": key, "error": str(e)})
            break
        except Exception as e:  # 4xx khác (cú pháp lọc không được hỗ trợ, ...)
            out.append({"key": key, "error": repr(e)[:200]})
            continue
        its = j.get("items", [])
        items_list = []
        for i in its[:12]:
            if _eff_date(i) is not None:
                eff = str(_eff_date(i).date())
            else:
                eff = None
            items_list.append((i.get("title"), eff,
                               (i.get("datePublished") or "")[:19], (i.get("dateCreated") or "")[:19],
                               _fields(i).get("SoVanBan"), _fields(i).get("TyGiaSo")))
        out.append({"key": key, "totalCount": j.get("totalCount"), "n": len(its),
                    "items": items_list})
    return out


def missing_weeks(have: set, cal: pd.DatetimeIndex, start: str) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """Các tuần (thứ Hai–thứ Hai kế) có ít nhất một phiên VN thiếu quan sát SBV."""
    miss = [d for d in cal if d >= pd.Timestamp(start) and d not in have]
    weeks = sorted({(d - pd.Timedelta(days=d.weekday())).normalize() for d in miss})
    return [(w, w + pd.Timedelta(days=7)) for w in weeks]


def backfill(cache: RawCache, api: str, weeks, field: str) -> dict:
    """Một yêu cầu cho mỗi tuần thiếu (lọc theo `field`), có phân trang nếu lastPage > 1."""
    got, n_new_items, stopped = [], 0, None
    for a, b in weeks:
        page = 1
        while True:
            key = f"week_{field}_{a:%Y%m%d}_{b:%Y%m%d}" + (f"_p{page}" if page > 1 else "")
            params = {"pageSize": 100, "page": page, "sort": f"{field}:asc",
                      "filter": f"{field} ge {a:%Y-%m-%d}T00:00:00Z and {field} lt {b:%Y-%m-%d}T00:00:00Z"}
            try:
                j, _ = _q(cache, api, key, params)
            except (SourceBlocked, BudgetExhausted) as e:
                stopped = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "reason": str(e), "week": str(a.date())}
                break
            n_new_items += len(j.get("items", []))
            got.append(key)
            if j.get("lastPage", 1) <= page:
                break
            page += 1
        if stopped:
            break
    return {"n_queries": len(got), "n_items": n_new_items, "stopped": stopped, "requests_this_run": cache.n_requests.get("sbv", 0)}


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--out", default="out_macro/")
    ap.add_argument("--diagnose-cache", action="store_true")
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--backfill", action="store_true")
    ap.add_argument("--field", default="datePublished", choices=["datePublished", "dateCreated", "dateModified"])
    ap.add_argument("--calendar", default="out_macro/macro_features_raw.parquet",
                    help="lịch phiên VN (cột date)")
    ap.add_argument("--start", default="2019-11-01", help="chỉ tải tuần thiếu từ ngày này (đệm 20 phiên trước 2020)")
    a = ap.parse_args(argv)
    cfg = yaml.safe_load(Path(a.config).read_text(encoding="utf-8"))
    out = Path(a.out)
    cache = RawCache(out / "raw", cfg["http"])
    api = cfg["sources"]["sbv_central_rate_api"]
    if a.diagnose_cache:
        print(cache_diagnosis(out / "raw" / "sbv").to_string())
    if a.probe:
        ok, why = cache.cooldown_ok("sbv")
        print("cooldown:", "OK" if ok else "CHƯA", "—", why)
        for r in probe(cache, api):
            print(json.dumps(r, ensure_ascii=False))
        print("requests:", cache.n_requests.get("sbv", 0))
    if a.backfill:
        from .sources.sbv import fetch_sbv_central
        cal = pd.DatetimeIndex(pd.read_parquet(a.calendar, columns=["date"])["date"])
        have = set(fetch_sbv_central(cache, api, cfg["start_date"], str(cal[-1].date()))["obs_date"])
        weeks = missing_weeks(have, cal, a.start)
        print(f"{len(weeks)} tuần còn thiếu từ {a.start}")
        print(json.dumps(backfill(cache, api, weeks, a.field), ensure_ascii=False))


if __name__ == "__main__":
    main()
