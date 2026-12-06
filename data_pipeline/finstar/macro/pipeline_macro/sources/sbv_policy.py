"""Lãi suất điều hành NHNN (lớp giải thích, không vào mô hình).

Nguồn: API công khai của cổng sbv.gov.vn mà chính trang "Lãi suất NHNN quy định" gọi:
`/o/headless-delivery/v1.0/content-structures/3450482/structured-contents?pageSize=100&sort=datePublished:desc`.
Chỉ đọc cache `raw/sbv/policyrate_cs3450482_p1.json` (không gọi mạng trong pipeline).

Mỗi bản ghi: tiêu đề (ngày dạng DD-MM-YYYY), `ngayApDung`, các dòng `banglaiSuats` (loaiLaiSuat, giaTri, vanBanQuyetDinh).
Ngày áp dụng: nếu `ngayApDung` sớm hơn ngày ký văn bản quyết định (mâu thuẫn — một quyết định không thể áp dụng trước khi
ký), dùng ngày trong tiêu đề bản ghi và gắn cờ `ngayApDung_truoc_ngay_ky`. Không điền các kỳ cổng không lưu.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

URL = "https://sbv.gov.vn/o/headless-delivery/v1.0/content-structures/3450482/structured-contents"


def _fields(fs: list, out: dict, rows: list):
    for f in fs:
        v = f.get("contentFieldValue", {}).get("data")
        if f["name"] == "banglaiSuats":
            r = {}
            _fields(f.get("nestedContentFields", []), r, rows)
            rows.append(r)
        else:
            out[f["name"]] = v
            for n in f.get("nestedContentFields", []):
                out[n["name"]] = n.get("contentFieldValue", {}).get("data")


def read_policy(raw_dir: Path) -> pd.DataFrame:
    p = raw_dir / "policyrate_cs3450482_p1.json"
    if not p.exists():
        return pd.DataFrame()
    meta = json.loads((raw_dir / "policyrate_cs3450482_p1.meta.json").read_text(encoding="utf-8"))
    out = []
    for it in json.loads(p.read_bytes()).get("items", []):
        top, rows = {}, []
        _fields(it.get("contentFields", []), top, rows)
        eff_field = pd.Timestamp(top.get("ngayApDung")).tz_convert("Asia/Ho_Chi_Minh").tz_localize(None).normalize() \
            if top.get("ngayApDung") else pd.NaT
        title_d = pd.to_datetime(it.get("title"), format="%d-%m-%Y", errors="coerce")
        for r in rows:
            m = re.search(r"ngày\s*(\d{1,2}/\d{1,2}/\d{4})", r.get("vanBanQuyetDinh") or "")
            signed = pd.to_datetime(m.group(1), dayfirst=True) if m else pd.NaT
            eff, flag = eff_field, ""
            if pd.notna(signed) and pd.notna(eff_field) and eff_field < signed:
                eff, flag = title_d, "ngayApDung_truoc_ngay_ky"
            out.append({"name": r.get("loaiLaiSuat"), "value_pct": float(str(r.get("giaTri", "")).replace("%", "").replace(",", ".")),
                        "decision": r.get("vanBanQuyetDinh"), "signed_date": signed, "ngayApDung_field": eff_field,
                        "title_date": title_d, "effective_date": eff, "flag": flag, "item_id": it.get("id"),
                        "published_at": it.get("datePublished"), "fetched_at": meta.get("fetched_at"),
                        "source_url": f"{URL} (item {it.get('id')}; trang: https://sbv.gov.vn/lãi-suất-nhnn-quy-định)"})
    return pd.DataFrame(out)
