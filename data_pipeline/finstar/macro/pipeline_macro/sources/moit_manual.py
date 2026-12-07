"""Bộ đọc offline các thông báo "điều hành giá xăng dầu" của Bộ Công Thương (vòng 2, mục 2 bước 3).

Đầu vào: manual_inputs/moit/YYYY-MM-DD.(html|htm|txt|pdf) do người dùng tải bằng trình duyệt (YYYY-MM-DD = ngày kỳ
điều hành), cùng các trang MOIT đã cache trong raw/moit/ann_YYYY-MM-DD.html. Không gọi mạng.

Trích cho mỗi tệp: giá bán tối đa E5RON92 và dầu điêzen 0,05S (đồng/lít), mức tăng/giảm so với kỳ trước như thông báo
ghi, giờ đăng (nếu trang có), giờ áp dụng ("không sớm hơn 15 giờ 00’ ngày ..."). PDF cần thư viện `pypdf`;
nếu thiếu thì tệp đó được báo `error`, không đoán.
"""
from __future__ import annotations

import html as _html
import re
from pathlib import Path

import numpy as np
import pandas as pd

NUM = r"(\d{1,3}(?:\.\d{3})+|\d{4,6})"
DELTA = r"(?:\(\s*(tăng|giảm)\s*" + r"(\d{1,3}(?:\.\d{3})*)" + r"\s*đồng/lít|\(\s*(giữ nguyên|không thay đổi))"
PATTERNS = {
    "e5ron92": re.compile(r"Xăng\s+(?:sinh học\s+)?E5\s*-?\s*RON\s*92(?:-II)?\s*:?\s*(?:không cao hơn|là|:)?\s*" + NUM
                          + r"\s*đồng/lít\s*" + DELTA + "?", re.I),
    "do005s": re.compile(r"Dầu\s+(?:điêzen|diesel|điezen|DO)\s*0[.,]05S(?:-II)?\s*:?\s*(?:không cao hơn|là|:)?\s*" + NUM
                         + r"\s*đồng/lít\s*" + DELTA + "?", re.I),
}
# Biến thể câu "mức X đồng/lít với xăng E5RON92" (bản tóm tắt công văn)
ALT = {
    "e5ron92": re.compile(NUM + r"\s*đồng/lít\s*(?:với|đối với)\s*xăng\s+E5\s*-?\s*RON\s*92", re.I),
    "do005s": re.compile(NUM + r"\s*đồng/lít\s*(?:với|đối với)\s*dầu\s+(?:điêzen|diesel|điezen)\s*0[.,]05S", re.I),
}
URL_DATE = re.compile(r"ngay-(\d{1,2})-(\d{1,2})-(20\d{2})")
PUB = re.compile(r"(?:Thứ\s*\d|Chủ nhật)\s*,\s*(\d{1,2}/\d{1,2}/\d{4})\s*\|\s*(\d{1,2}:\d{2})")
EFF = re.compile(r"(?:không sớm hơn|Áp dụng từ)\s*(\d{1,2})\s*giờ\s*(\d{2})\S*\s*(?:phút\s*)?ngày\s*(\d{1,2})\s*tháng\s*(\d{1,2})\s*năm\s*(\d{4})", re.I)
FNAME = re.compile(r"(?:^|_)(\d{4}-\d{2}-\d{2})(?:[_-]\w+)?$")


def _text(p: Path) -> str:
    suf = p.suffix.lower()
    if suf == ".pdf":
        from pypdf import PdfReader  # ImportError -> báo lỗi cho tệp này
        t = "\n".join(pg.extract_text() or "" for pg in PdfReader(str(p)).pages)
    else:
        raw = p.read_bytes().decode("utf-8", "replace")
        if suf in (".html", ".htm"):
            raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
            raw = _html.unescape(re.sub(r"<[^>]+>", " ", raw))
        t = raw
    return re.sub(r"\s+", " ", t)


def _int(s: str) -> int:
    return int(s.replace(".", ""))


def parse_file(p: Path, url: str | None = None) -> dict:
    m = FNAME.search(p.stem)
    row = {"file": p.name, "url": url, "period": pd.Timestamp(m.group(1)) if m else pd.NaT, "period_from": "file" if m else None,
           "error": ""}
    try:
        t = _text(p)
    except Exception as e:
        row["error"] = f"không đọc được: {e!r}"[:200]
        return row
    for k, rx in PATTERNS.items():
        hit = rx.search(t)
        row[k] = _int(hit.group(1)) if hit else None
        if hit is None and ALT[k].search(t):
            row[k] = _int(ALT[k].search(t).group(1))
            row[f"{k}_delta"] = None
            continue
        if hit and hit.group(2):
            row[f"{k}_delta"] = (1 if hit.group(2).lower() == "tăng" else -1) * _int(hit.group(3))
        elif hit and hit.group(4):
            row[f"{k}_delta"] = 0
        else:
            row[f"{k}_delta"] = None
    pub = PUB.search(t)
    row["published_vn"] = pd.to_datetime(f"{pub.group(1)} {pub.group(2)}", dayfirst=True) if pub else pd.NaT
    eff = EFF.search(t)
    if eff and row["period_from"] is None:
        row["period_from"] = "effective"
    try:
        row["effective_vn"] = (pd.Timestamp(int(eff.group(5)), int(eff.group(4)), int(eff.group(3)), int(eff.group(1)), int(eff.group(2)))
                               if eff else pd.NaT)
    except ValueError:  # giờ/ngày không hợp lệ trong văn bản (ví dụ "24 giờ"): không suy ngày áp dụng từ câu này
        row["effective_vn"] = pd.NaT
    if pd.isna(row["period"]) and pd.notna(row["effective_vn"]):
        row["period"] = row["effective_vn"].normalize()
    if pd.isna(row["period"]) and url and URL_DATE.search(url):
        d, m, y = URL_DATE.search(url).groups()
        row["period"] = pd.Timestamp(int(y), int(m), int(d))
        row["period_from"] = "url"
    if row.get("e5ron92") is None and row.get("do005s") is None:
        row["error"] = "không tìm thấy giá E5RON92/DO 0,05S trong văn bản"
    elif pd.notna(row["effective_vn"]) and pd.notna(row["period"]) and row["effective_vn"].normalize() != row["period"]:
        row["error"] = f"ngày tên tệp {row['period'].date()} khác ngày áp dụng {row['effective_vn'].date()}"
    return row


def parse_dirs(manual_dir: Path, raw_moit_dir: Path | None = None) -> pd.DataFrame:
    files = []
    if manual_dir.exists():
        files += sorted(p for p in manual_dir.iterdir() if p.suffix.lower() in (".html", ".htm", ".txt", ".pdf"))
    if raw_moit_dir is not None and raw_moit_dir.exists():
        files += sorted(raw_moit_dir.glob("ann_*.html"))
    cols = ["file", "period", "e5ron92", "e5ron92_delta", "do005s", "do005s_delta", "published_vn", "effective_vn", "error"]
    df = pd.DataFrame([parse_file(p) for p in files], columns=cols)
    return df.sort_values(["period", "file"]).reset_index(drop=True)


def parse_crawled(raw_moit_dir: Path) -> pd.DataFrame:
    """Đọc mọi trang MOIT đã cache (art_*.html) kèm URL gốc từ .meta.json."""
    import json
    rows = []
    for p in sorted(raw_moit_dir.glob("art_*.html")):
        mp = p.with_name(p.stem + ".meta.json")
        meta = json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else {}
        r = parse_file(p, meta.get("url"))
        r["fetched_at"] = meta.get("fetched_at")
        rows.append(r)
    return pd.DataFrame(rows)


def build_petrol_series(df: pd.DataFrame, col: str, lo: float = 1e4, hi: float = 5e4) -> tuple[pd.DataFrame, dict]:
    """Một dòng cho mỗi kỳ (ngày áp dụng). Nhiều trang cùng kỳ: lấy giá xuất hiện nhiều nhất, ghi xung đột.
    P_prev ưu tiên lấy từ mức tăng/giảm ghi trong chính thông báo (= giá kỳ ngay trước theo văn bản gốc)."""
    d = df.dropna(subset=["period", col]).copy()
    d = d[(d[col] >= lo) & (d[col] <= hi)]  # chặn lỗi đọc thô (giá ngoài 10.000–50.000 đồng/lít không phải giá bán lẻ)
    info = {"n_pages_with_price": int(len(d))}
    rows, conflicts = [], []
    for per, g in d.groupby("period"):
        vc = g[col].value_counts()
        v = int(vc.index[0])
        if len(vc) > 1:
            conflicts.append({"period": str(per.date()), "values": vc.to_dict()})
        gg = g[g[col] == v].sort_values("published_vn")
        deltas = gg[f"{col}_delta"].dropna()
        rows.append({"obs_date": per, "value": float(v), "delta_stated": float(deltas.iloc[0]) if len(deltas) else np.nan,
                     "source_url": gg["url"].dropna().iloc[0] if gg["url"].notna().any() else gg["file"].iloc[0],
                     "published_vn": gg["published_vn"].dropna().min() if gg["published_vn"].notna().any() else pd.NaT,
                     "fetched_at": gg["fetched_at"].dropna().iloc[0] if "fetched_at" in gg and gg["fetched_at"].notna().any() else None,
                     "n_pages": int(len(g))})
    s = pd.DataFrame(rows).sort_values("obs_date").reset_index(drop=True)
    if len(s):
        diff = s["value"] - s["value"].shift(1)
        both = s["delta_stated"].notna() & diff.notna()
        s["consistent_with_prev"] = np.where(both, (diff - s["delta_stated"]).abs() < 0.5, np.nan)
        info.update(n_periods=int(len(s)), first=str(s["obs_date"].min().date()), last=str(s["obs_date"].max().date()),
                    n_checkable=int(both.sum()), n_consistent=int((s["consistent_with_prev"] == 1).sum()),
                    conflicts=conflicts, min=float(s["value"].min()), max=float(s["value"].max()))
    return s, info


# --------------------------------------------------------------------------------------------- vòng 3 mục 2
WEEKLY_START = pd.Timestamp("2023-11-23")  # Nghị định 80/2023: kỳ điều hành thứ Năm hằng tuần
# Nghị quyết 36/NQ-CP ngày 06/03/2026 cho phép điều hành sớm/ngoài lịch khi giá thế giới biến động > 7% (nêu trong chính các
# thông báo MOIT 2026); thông báo 12/03/2026 áp dụng "từ 22h" → có kỳ không rơi vào thứ Năm.
FLEX_START = pd.Timestamp("2026-03-06")


def _cycle_days(d: pd.Timestamp) -> int:
    return 7 if d >= WEEKLY_START else 11


def classify_mismatches(s: pd.DataFrame) -> pd.DataFrame:
    """Kỳ có mức thay đổi ghi trong thông báo nhưng (giá kỳ này − giá kỳ liền trước trong chuỗi) không khớp:
    'giải thích được' nếu khoảng cách tới kỳ liền trước lớn hơn chu kỳ điều hành (có chỗ cho một kỳ bị thiếu), ngược lại
    'chưa giải thích được'."""
    d = s.copy()
    d["prev_date"] = d["obs_date"].shift(1)
    d["gap_days"] = (d["obs_date"] - d["prev_date"]).dt.days
    m = d[d["consistent_with_prev"] == 0].copy()
    m["implied_prev_price"] = m["value"] - m["delta_stated"]
    m["series_prev_price"] = d["value"].shift(1)[m.index]
    m["status"] = np.where(m["gap_days"] > [_cycle_days(x) for x in m["obs_date"]], "giải thích được (kỳ liền trước bị thiếu)",
                           np.where(m["obs_date"] >= FLEX_START,
                                    "có thể giải thích (kỳ ngoài lịch thứ Năm: cơ chế điều hành linh hoạt từ 06/03/2026)",
                                    "chưa giải thích được"))
    return m[["obs_date", "value", "delta_stated", "prev_date", "gap_days", "implied_prev_price", "series_prev_price", "status"]]


def missing_periods(s: pd.DataFrame, fill_log: list[dict], end: pd.Timestamp) -> pd.DataFrame:
    """Danh sách kỳ còn thiếu kèm lý do: thứ Năm (từ 23/11/2023) chưa có trong chuỗi; trước đó chỉ liệt kê khoảng nghi thiếu."""
    have = set(s["obs_date"])
    log = {r["period"]: r for r in fill_log}
    rows = []
    for d in pd.date_range(WEEKLY_START, end, freq="W-THU"):
        if d in have:
            continue
        r = log.get(str(d.date()))
        # kỳ lệch ngày (lễ, điều hành linh hoạt) có thể đã có ở ngày khác trong cùng tuần
        near = [x for x in have if abs((x - d).days) <= 3]
        if near:
            reason = "có kỳ trong cùng tuần ở ngày " + ", ".join(str(x.date()) for x in near)
        elif r:
            reason = r["status"]
        else:
            reason = "chưa thử (hết hạn mức yêu cầu)"
        rows.append({"period": d.date(), "kind": "thứ Năm kỳ tuần",
                     "reason": reason,
                     "tried_urls": len(r["tried"]) if r else 0})
    old = classify_mismatches(s)
    old = old[old["obs_date"] < WEEKLY_START]
    for x in old.itertuples():
        rows.append({"period": f"{x.prev_date.date()}..{x.obs_date.date()}", "kind": "khoảng nghi thiếu (chu kỳ 10 ngày)",
                     "reason": "mức thay đổi trong thông báo không khớp kỳ liền trước; ngày kỳ thiếu không suy được, không có trang tìm thấy",
                     "tried_urls": 0})
    return pd.DataFrame(rows)


def coverage_by_year(s: pd.DataFrame, petrol_feature: pd.Series) -> pd.DataFrame:
    """Số kỳ, khoảng trống dài nhất, số phiên không phủ theo năm (phiên không phủ = petrol_chg_last NaN)."""
    s = s.sort_values("obs_date").copy()
    s["gap"] = s["obs_date"].diff().dt.days
    T = petrol_feature.index
    rows = []
    for y in sorted(set(T.year)):
        sy = s[s["obs_date"].dt.year == y]
        Ty = T[T.year == y]
        rows.append({"năm": y, "số kỳ": int(len(sy)), "khoảng trống dài nhất (ngày)": int(sy["gap"].max()) if len(sy) else None,
                     "số phiên": int(len(Ty)), "phiên không phủ": int(petrol_feature.loc[Ty].isna().sum()),
                     "% phủ": round(float(petrol_feature.loc[Ty].notna().mean() * 100), 2)})
    return pd.DataFrame(rows)
