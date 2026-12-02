"""Relation graph ("Đồ thị quan hệ") of the DB explorer: precomputed JSON written offline by BE/scripts/export_kg.py.

No pandas or parquet at request time. Each file is read once per change (mtime + size) and kept in memory with its gzip
body and ETag. Admin-only data: `private, no-cache`, so the browser revalidates (304) and no shared cache keeps a copy.
"""

from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path
from typing import Any

from fastapi import Request, Response

from app.core.config import get_settings
from app.core.exceptions import AppError

GRAPH, EVIDENCE = "kg_graph.json", "kg_evidence.json"
CACHE = {"Cache-Control": "private, no-cache", "Vary": "Accept-Encoding"}

_files: dict[str, tuple[tuple[int, int], bytes, bytes, str]] = {}  # name -> (stamp, raw, gzip, etag)
_evidence: tuple[str, dict[str, Any]] | None = None  # (etag of kg_evidence.json, parsed)


def kg_dir() -> Path:
    custom = get_settings().kg_dir
    return Path(custom) if custom else Path(__file__).resolve().parents[3] / "data" / "kg"


def _load(name: str) -> tuple[bytes, bytes, str]:
    path = kg_dir() / name
    try:
        st = path.stat()
    except FileNotFoundError as exc:
        raise AppError(
            code="not_found", message="Chưa có dữ liệu đồ thị quan hệ (chạy BE/scripts/export_kg.py).", status_code=404
        ) from exc
    stamp = (st.st_mtime_ns, st.st_size)
    hit = _files.get(name)
    if hit is None or hit[0] != stamp:
        raw = path.read_bytes()
        hit = (stamp, raw, gzip.compress(raw, 6), '"' + hashlib.sha256(raw).hexdigest()[:24] + '"')
        _files[name] = hit
    return hit[1], hit[2], hit[3]


def _respond(request: Request, raw: bytes, gz: bytes, etag: str) -> Response:
    headers = {**CACHE, "ETag": etag}
    if etag in request.headers.get("if-none-match", ""):
        return Response(status_code=304, headers=headers)
    if "gzip" in request.headers.get("accept-encoding", ""):
        return Response(gz, media_type="application/json", headers={**headers, "Content-Encoding": "gzip"})
    return Response(raw, media_type="application/json", headers=headers)


def graph(request: Request) -> Response:
    return _respond(request, *_load(GRAPH))


def evidence(request: Request, edge_id: str) -> Response:
    global _evidence
    raw, _, etag = _load(EVIDENCE)
    if _evidence is None or _evidence[0] != etag:
        _evidence = (etag, json.loads(raw))
    items = _evidence[1].get(edge_id)
    if items is None:
        raise AppError(code="not_found", message="Không có cạnh này trong đồ thị.", status_code=404)
    body = json.dumps(items, ensure_ascii=False, separators=(",", ":")).encode()
    return _respond(request, body, gzip.compress(body, 6), f'"{etag.strip(chr(34))}-{edge_id}"')
