import asyncio
from datetime import date
from unittest.mock import AsyncMock, MagicMock

import pytest
from sqlalchemy.exc import DBAPIError

from app.core.exceptions import AppError
from app.modules.benchmark import service


def _conn_failing() -> MagicMock:
    conn = MagicMock()
    conn.execute = AsyncMock(side_effect=DBAPIError("select", {}, Exception("relation does not exist")))
    conn.rollback = AsyncMock()
    return conn


def test_empty_when_schema_missing():
    conn = _conn_failing()
    assert asyncio.run(service.status(conn)) == {"n_sealed": 0, "first": None, "last": None, "n_scored": 0}
    assert asyncio.run(service.leaderboard(conn)) == {"cumulative": [], "paired": []}
    assert asyncio.run(service.sessions(conn, 30, 0)) == []


def test_unknown_session_is_404():
    with pytest.raises(AppError) as e:
        asyncio.run(service.session_detail(_conn_failing(), date(2026, 10, 22)))
    assert e.value.status_code == 404
