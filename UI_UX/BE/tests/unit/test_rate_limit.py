import pytest
from fastapi import Request

from app.core.exceptions import AppError
from app.core.rate_limit import _hits, rate_limit


def _request(ip: str) -> Request:
    return Request({"type": "http", "headers": [(b"cf-connecting-ip", ip.encode())], "client": ("127.0.0.1", 1)})


async def test_rate_limit_blocks_after_limit() -> None:
    _hits.clear()
    check = rate_limit("t", limit=2, window_seconds=60)
    await check(_request("1.1.1.1"))
    await check(_request("1.1.1.1"))
    with pytest.raises(AppError) as exc:
        await check(_request("1.1.1.1"))
    assert exc.value.status_code == 429
    await check(_request("2.2.2.2"))  # other clients are unaffected
