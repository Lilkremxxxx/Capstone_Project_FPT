"""Lấp kỳ xăng còn thiếu bằng URL sinh theo ngày (phương án bổ sung của prompt bản cuối mục 3.2; vòng 3 mục 2.2).

Chỉ áp dụng cho giai đoạn kỳ điều hành cố định thứ Năm hằng tuần (Nghị định 80/2023, kỳ đầu 23/11/2023). Với mỗi thứ Năm
chưa có trong chuỗi, thử lần lượt các mẫu đường dẫn MOIT đã dùng nhiều nhất (rút từ các URL đã thu được), dừng ở mẫu đầu
tiên có trang thật. Trang không tồn tại: MOIT trả trang "Page not found" kèm mã 200 → ghi "không có trang".
Giai đoạn trước 23/11/2023 (chu kỳ 10 ngày, ngày lệch theo lễ/tết) không đoán được ngày → chỉ liệt kê khoảng nghi thiếu.

  python -m pipeline_macro.sources.moit_fill     # ≤ 250 yêu cầu/lần, 1 yêu cầu/10 giây, chạy tiếp từ cache
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import yaml

from ..fetch import BudgetExhausted, RawCache, SourceBlocked
from .moit_manual import build_petrol_series, parse_crawled, parse_dirs, parse_file

ROOT = "https://moit.gov.vn"
TEMPLATES = [  # theo tần suất trong các URL đã thu (2024–2026)
    "/tin-tuc/mot-so-thong-tin-ve-viec-dieu-hanh-gia-xang-dau-ngay-{d}-{m}-{y}.html",
    "/tin-tuc/thong-tin-ve-viec-dieu-hanh-gia-xang-dau-ngay-{d}-{m}-{y}.html",
    "/tin-tuc/thong-bao/mot-so-thong-tin-ve-viec-dieu-hanh-gia-xang-dau-ngay-{d}-{m}-{y}.html",
    "/tin-tuc/thong-bao/thong-tin-dieu-hanh-gia-xang-dau-ngay-{d}-{m}-{y}.html",
]
WEEKLY_START = pd.Timestamp("2023-11-23")


def last_completed_day(cutoff_hour: int = 17) -> pd.Timestamp:
    """Ngày đã chốt gần nhất theo giờ VN; trước giờ chốt thì lùi một ngày."""
    now = datetime.now(timezone(timedelta(hours=7)))
    return pd.Timestamp(now.date() - timedelta(days=1 if now.hour < cutoff_hour else 0))


def _key(url: str) -> str:
    return f"art_{hashlib.sha1(url.encode('utf-8')).hexdigest()[:12]}"


def is_not_found(body: bytes) -> bool:
    head = body[:3000].decode("utf-8", "replace")
    return "<title>Page not found" in head or 'pageId: "404"' in body.decode("utf-8", "replace")


def current_series(raw_moit: Path, manual: Path) -> pd.DataFrame:
    df = pd.concat([parse_dirs(manual, raw_moit), parse_crawled(raw_moit)], ignore_index=True)
    return build_petrol_series(df, "e5ron92")[0]


def missing_thursdays(s: pd.DataFrame, end: pd.Timestamp) -> list[pd.Timestamp]:
    have = set(s["obs_date"])
    return [d for d in pd.date_range(WEEKLY_START, end, freq="W-THU") if d not in have]


def fill(cache: RawCache, days: list[pd.Timestamp], root: Path) -> tuple[list[dict], str | None]:
    log, stopped = [], None
    for d in days:
        res = {"period": str(d.date()), "tried": [], "status": None, "url": None}
        for tpl in TEMPLATES:
            url = ROOT + tpl.format(d=d.day, m=d.month, y=d.year)
            try:
                body, _ = cache.get("moit", _key(url), url, ext="html")
            except (SourceBlocked, BudgetExhausted) as e:
                stopped = str(e)
                break
            except Exception as e:
                res["tried"].append({"url": url, "error": repr(e)[:120]})
                continue
            res["tried"].append({"url": url, "found": not is_not_found(body)})
            if not is_not_found(body):
                r = parse_file(root / f"{_key(url)}.html", url)
                res.update(url=url, status="có giá" if pd.notna(r.get("e5ron92")) else "trang không đọc được giá")
                break
        if stopped:
            break
        res["status"] = res["status"] or "không có trang (mọi mẫu URL trả 404)"
        log.append(res)
    return log, stopped


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--out", default="out_macro/")
    a = ap.parse_args(argv)
    cfg = yaml.safe_load(Path(a.config).read_text(encoding="utf-8"))
    out = Path(a.out)
    cache = RawCache(out / "raw", cfg["http"])
    s = current_series(out / "raw" / "moit", Path(cfg.get("manual_moit_dir", "manual_inputs/moit")))
    days = missing_thursdays(s, last_completed_day(cfg.get("session_cutoff_hour", 17)))
    log, stopped = fill(cache, days, out / "raw" / "moit")
    with open(out / "raw" / "moit" / "_fill_log.jsonl", "a", encoding="utf-8") as f:
        for r in log:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps({"n_missing_thursdays": len(days), "n_processed": len(log), "stopped": stopped,
                      "n_requests_this_run": cache.n_requests.get("moit", 0),
                      "status": pd.Series([r["status"] for r in log]).value_counts().to_dict()}, ensure_ascii=False))


if __name__ == "__main__":
    main()
