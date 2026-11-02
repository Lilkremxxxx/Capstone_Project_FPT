"""Khi nguồn bị chặn/lỗi: lùi về bản cache cùng họ khóa (cả hậu tố YYYY-MM-DD lẫn YYYYMMDD), không chết cả run."""
import json
import hashlib

import pytest

from pipeline_macro.fetch import RawCache


def _put(root, source, stem, body, fetched_at, ext="json"):
    d = root / source
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{stem}.{ext}").write_bytes(body)
    meta = {"sha256": hashlib.sha256(body).hexdigest(), "fetched_at": fetched_at}
    (d / f"{stem}.meta.json").write_text(json.dumps(meta), encoding="utf-8")


def test_stale_fallback_matches_yyyymmdd_family(tmp_path):
    cache = RawCache(tmp_path, {})
    _put(tmp_path, "sbv", "centralrate_20260101_20261006", b'{"a":1}', "2026-10-06T10:00:00+07:00")
    _put(tmp_path, "sbv", "centralrate_20260101_20261015", b'{"a":2}', "2026-10-15T10:00:00+07:00")
    body, meta = cache._stale_fallback("sbv", "centralrate_20260101_20261017", "json", RuntimeError("chặn"))
    assert body == b'{"a":2}'  # lấy bản mới nhất cùng họ


def test_stale_fallback_matches_iso_family(tmp_path):
    cache = RawCache(tmp_path, {})
    _put(tmp_path, "fred", "DCOILBRENTEU_2026-10-15", b"x", "2026-10-15T10:00:00+07:00", ext="csv")
    body, _ = cache._stale_fallback("fred", "DCOILBRENTEU_2026-10-17", "csv", RuntimeError("lỗi"))
    assert body == b"x"


def test_stale_fallback_without_cache_raises(tmp_path):
    cache = RawCache(tmp_path, {})
    with pytest.raises(RuntimeError):
        cache._stale_fallback("sbv", "centralrate_20260101_20261017", "json", RuntimeError("chặn"))
