"""Read-only engine on fin_cap (role fin_read). Market pages read here; nothing in the web app writes to it."""

from __future__ import annotations

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncConnection, create_async_engine

from app.core.config import get_settings
from app.core.exceptions import AppError

_url = get_settings().fincap_database_url
fincap_engine = (
    create_async_engine(
        _url,
        pool_size=2,
        max_overflow=2,
        pool_pre_ping=True,
        connect_args={"server_settings": {"statement_timeout": "8000"}},
    )
    if _url
    else None
)


async def get_fincap() -> AsyncGenerator[AsyncConnection, None]:
    if fincap_engine is None:
        raise AppError("market_unavailable", "FINCAP_DATABASE_URL chưa cấu hình.", 503)
    async with fincap_engine.connect() as conn:
        yield conn
