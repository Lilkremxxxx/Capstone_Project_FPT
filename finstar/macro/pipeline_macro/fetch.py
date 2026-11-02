"""HTTP có cache: mọi phản hồi gốc được lưu vào raw/ kèm sha256 và thời điểm kéo.

Không giả trình duyệt, không proxy. Gặp 401/403/captcha thì ném SourceBlocked.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests


class SourceBlocked(RuntimeError):
    pass


class BudgetExhausted(RuntimeError):
    pass


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def polite_user_agent() -> str:
    """UA tự khai báo cho nguồn nhà nước. CONTACT_EMAIL chỉ lấy từ biến môi trường; không có thì bỏ phần contact."""
    contact = os.environ.get("CONTACT_EMAIL", "").strip()
    return f"FinSTAR-research/1.0 (academic project; contact: {contact})" if contact else "FinSTAR-research/1.0 (academic project)"


class RawCache:
    """Kho raw/: <source>/<key>.<ext> + <key>.meta.json.

    Nguồn "lịch sự" (cấu hình http.polite, ví dụ sbv, moit): UA tự khai báo, giãn cách riêng, trần số yêu cầu mỗi lần
    chạy, cooldown sau 403/429 (ghi vào raw/<source>/_blocked.json), gặp 403/429 thì dừng ngay, không thử lại.
    """

    def __init__(self, root: Path, http_cfg: dict, refresh: bool = False):
        self.root = Path(root)
        self.cfg = http_cfg
        self.refresh = refresh
        self._last = 0.0
        self.n_requests: dict[str, int] = {}
        self.stale: list[dict] = []  # nguồn không tải được hôm nay, dùng bản cache cũ (ghi vào source_status.json)

    def status_report(self) -> list[dict]:
        return list(self.stale)

    def _stale_fallback(self, source: str, key: str, ext: str, err: Exception):
        """Khi tải mới lỗi: lấy bản cache gần nhất cùng họ khóa (bỏ hậu tố ngày), gắn cờ stale. Không có thì ném lại lỗi."""
        family = re.sub(r"_(\d{4}-\d{2}-\d{2}|\d{8})$", "", key)  # bỏ hậu tố ngày (YYYY-MM-DD hoặc YYYYMMDD)
        d = self.root / source
        cands = []
        if d.exists():
            for p in d.iterdir():
                if p.name.endswith(f".{ext}") and (p.stem == family or p.stem.startswith(family + "_")):
                    mp = d / f"{p.stem}.meta.json"
                    if mp.exists():
                        cands.append((json.loads(mp.read_text(encoding="utf-8")), p))
        if not cands:
            raise err
        meta, bp = max(cands, key=lambda c: c[0].get("fetched_at", ""))
        body = bp.read_bytes()
        if sha256_bytes(body) != meta["sha256"]:
            raise RuntimeError(f"sha256 không khớp với cache: {bp}") from err
        info = {"source": source, "key": key, "reason": f"{type(err).__name__}: {err}", "used": bp.stem,
                "used_fetched_at": meta.get("fetched_at")}
        self.stale.append(info)
        return body, dict(meta, stale=True, stale_reason=info["reason"], stale_from=bp.stem)

    # --- nguồn lịch sự -------------------------------------------------------------------------------------------
    def _polite(self, source: str) -> dict | None:
        return (self.cfg.get("polite") or {}).get(source)

    def _blocked_path(self, source: str) -> Path:
        d = self.root / source
        d.mkdir(parents=True, exist_ok=True)
        return d / "_blocked.json"

    def blocked_state(self, source: str) -> dict | None:
        p = self._blocked_path(source)
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None

    def _record_block(self, source: str, status, url: str):
        st = {"last_block_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "status": status,
              "url": url, "n_requests_this_run": self.n_requests.get(source, 0)}
        self._blocked_path(source).write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")

    def cooldown_ok(self, source: str) -> tuple[bool, str]:
        pol = self._polite(source)
        st = self.blocked_state(source)
        if not pol or not st:
            return True, "chưa ghi nhận lần chặn nào"
        last = datetime.fromisoformat(st["last_block_at"])
        hrs = (datetime.now(timezone.utc) - last).total_seconds() / 3600
        need = float(pol["cooldown_hours"])
        return hrs >= need, f"lần chặn gần nhất {st['last_block_at']} ({hrs:.1f} giờ trước, cần ≥ {need} giờ)"

    def _paths(self, source: str, key: str, ext: str):
        d = self.root / source
        d.mkdir(parents=True, exist_ok=True)
        return d / f"{key}.{ext}", d / f"{key}.meta.json"

    def meta(self, source: str, key: str, ext: str) -> dict:
        _, mp = self._paths(source, key, ext)
        return json.loads(mp.read_text(encoding="utf-8"))

    def _write(self, source, key, ext, body: bytes, meta: dict):
        bp, mp = self._paths(source, key, ext)
        bp.write_bytes(body)
        meta = dict(meta, sha256=sha256_bytes(body), bytes=len(body),
                    fetched_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        mp.write_text(json.dumps(meta, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
        return meta

    def cached(self, source, key, ext):
        bp, mp = self._paths(source, key, ext)
        if bp.exists() and mp.exists() and not self.refresh:
            m = json.loads(mp.read_text(encoding="utf-8"))
            if sha256_bytes(bp.read_bytes()) != m["sha256"]:
                raise RuntimeError(f"sha256 không khớp với cache: {bp}")
            return bp.read_bytes(), m
        return None

    def _throttle(self, source: str):
        pol = self._polite(source)
        gap = pol["min_interval_sec"] if pol else \
            self.cfg.get("min_interval_sec_by_source", {}).get(source, self.cfg["min_interval_sec"])
        wait = gap - (time.monotonic() - self._last)
        if wait > 0:
            time.sleep(wait)
        self._last = time.monotonic()

    def get(self, source: str, key: str, url: str, params: dict | None = None,
            headers: dict | None = None, ext: str = "bin", data: dict | None = None):
        """GET (mặc định) hoặc POST khi có `data`. Lỗi mạng/bị chặn/cooldown -> bản cache cũ gần nhất (stale), nếu có."""
        try:
            return self._get_network(source, key, url, params, headers, ext, data)
        except (SourceBlocked, BudgetExhausted, RuntimeError, requests.RequestException) as e:
            return self._stale_fallback(source, key, ext, e)

    def _get_network(self, source: str, key: str, url: str, params: dict | None = None,
                     headers: dict | None = None, ext: str = "bin", data: dict | None = None):
        """GET (mặc định) hoặc POST khi có `data` (biểu mẫu). Thân trả về luôn được cache theo `key`."""
        hit = self.cached(source, key, ext)
        if hit:
            return hit
        pol = self._polite(source)
        if pol:
            ok, why = self.cooldown_ok(source)
            if not ok:
                raise SourceBlocked(f"{source}: đang cooldown — {why}")
            if self.n_requests.get(source, 0) >= int(pol["max_requests_per_run"]):
                raise BudgetExhausted(f"{source}: đã dùng hết {pol['max_requests_per_run']} yêu cầu cho lần chạy này")
        last_err = None
        for attempt in range(self.cfg["retries"] + 1):
            self._throttle(source)
            try:
                # Request độc lập, không giữ cookie giữa các lần gọi (xem DECISIONS.md)
                h = dict(headers or {})
                if pol:
                    h["User-Agent"] = polite_user_agent()
                elif self.cfg.get("user_agent"):
                    h["User-Agent"] = self.cfg["user_agent"]
                self.n_requests[source] = self.n_requests.get(source, 0) + 1
                if data is None:
                    r = requests.get(url, params=params, headers=h, timeout=self.cfg["timeout_sec"])
                else:
                    r = requests.post(url, params=params, data=data, headers=h, timeout=self.cfg["timeout_sec"])
            except requests.RequestException as e:
                last_err = e
                if pol:  # nguồn lịch sự: không dồn lần thử
                    break
                time.sleep(self.cfg["backoff_sec"] * 2 ** attempt)
                continue
            body_head = r.content[:4000].lower()
            if r.status_code in (401, 403) or b"captcha" in body_head or (pol and r.status_code == 429):
                if pol:
                    self._record_block(source, r.status_code, r.url)
                raise SourceBlocked(f"{source}: HTTP {r.status_code} tại {r.url}")
            if r.status_code == 429 or r.status_code >= 500:
                last_err = RuntimeError(f"HTTP {r.status_code}")
                time.sleep(self.cfg["backoff_sec"] * 2 ** attempt)
                continue
            r.raise_for_status()
            meta = {"source": source, "url": url, "params": params or {}, "method": "GET" if data is None else "POST",
                    "form": {k: v for k, v in (data or {}).items() if k != "securityToken"},
                    "status": r.status_code, "content_type": r.headers.get("content-type")}
            # Không bao giờ ghi header (có thể chứa khóa API) vào meta.
            return r.content, self._write(source, key, ext, r.content, meta)
        raise RuntimeError(f"{source}: thất bại sau {self.cfg['retries'] + 1} lần thử: {last_err!r}")

    def get_frame(self, source: str, key: str, producer, meta: dict) -> tuple[pd.DataFrame, dict]:
        """Cache cho thư viện bao ngoài (yfinance, vnstock): lưu kết quả dạng CSV."""
        hit = self.cached(source, key, "csv")
        if hit is None:
            try:
                df = producer()
            except Exception as e:  # noqa: BLE001 - mọi lỗi thư viện ngoài đều đi qua đường lùi stale
                body, m = self._stale_fallback(source, key, "csv", e)
                return pd.read_csv(io.BytesIO(body)), m
            body = df.to_csv(index=False, lineterminator="\n").encode("utf-8")
            hit = (body, self._write(source, key, "csv", body, meta))
        body, m = hit
        return pd.read_csv(io.BytesIO(body)), m
