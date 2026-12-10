from __future__ import annotations

import time
from collections import defaultdict, deque
from collections.abc import Callable

from fastapi import Request

from app.core.exceptions import AppError

# shortcut: per-process memory, resets on restart and is not shared across workers; move to Redis if we run >1 worker.
_hits: dict[str, deque[float]] = defaultdict(deque)


def too_many(limit: int, window_seconds: int) -> AppError:
    return AppError(
        code="rate_limited",
        message="Too many attempts. Try again later.",
        status_code=429,
        details={"limit": limit, "window_seconds": window_seconds},
    )


def _recent(key: str, window_seconds: int) -> deque[float]:
    now = time.monotonic()
    if len(_hits) > 5000:  # keys are client-chosen: drop those idle > 1 h
        for stale in [k for k, q in _hits.items() if not q or now - q[-1] > 3600]:
            del _hits[stale]
    hits = _hits[key]
    while hits and now - hits[0] > window_seconds:
        hits.popleft()
    return hits


def hit(key: str, *, limit: int, window_seconds: int) -> None:
    """Count one attempt under `key`; raise 429 once more than `limit` happen inside the window."""
    hits = _recent(key, window_seconds)
    if len(hits) >= limit:
        raise too_many(limit, window_seconds)
    hits.append(time.monotonic())


def clear(key: str) -> None:
    _hits.pop(key, None)


def rate_limit(bucket: str, *, limit: int, window_seconds: int) -> Callable:
    async def dependency(request: Request) -> None:
        host = request.client.host if request.client else "unknown"
        # the tunnel connects from localhost; from anywhere else the header is attacker-controlled
        identity = (request.headers.get("cf-connecting-ip") or host) if host == "127.0.0.1" else host
        hit(f"{bucket}:{identity}", limit=limit, window_seconds=window_seconds)

    return dependency
