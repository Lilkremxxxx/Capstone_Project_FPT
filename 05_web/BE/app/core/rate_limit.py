from __future__ import annotations

import time
from collections import defaultdict, deque
from collections.abc import Callable

from fastapi import Request

from app.core.exceptions import AppError

# shortcut: per-process memory, resets on restart and is not shared across workers; move to Redis if we run >1 worker.
_hits: dict[str, deque[float]] = defaultdict(deque)


def hit(key: str, *, limit: int, window_seconds: int) -> None:
    """Count one attempt under `key`; raise 429 once more than `limit` happen inside the window."""
    now = time.monotonic()
    if len(_hits) > 5000:  # keys are client-chosen: drop those idle > 1 h
        for stale in [k for k, q in _hits.items() if not q or now - q[-1] > 3600]:
            del _hits[stale]
    hits = _hits[key]
    while hits and now - hits[0] > window_seconds:
        hits.popleft()
    if len(hits) >= limit:
        raise AppError(
            code="rate_limited",
            message="Too many attempts. Try again later.",
            status_code=429,
            details={"limit": limit, "window_seconds": window_seconds},
        )
    hits.append(now)


def rate_limit(bucket: str, *, limit: int, window_seconds: int) -> Callable:
    async def dependency(request: Request) -> None:
        identity = request.headers.get("cf-connecting-ip") or (request.client.host if request.client else "unknown")
        hit(f"{bucket}:{identity}", limit=limit, window_seconds=window_seconds)

    return dependency
