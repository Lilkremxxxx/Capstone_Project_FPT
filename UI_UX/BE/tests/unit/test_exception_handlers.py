import httpx
from fastapi import FastAPI
from sqlalchemy.exc import DBAPIError

from app.api.exception_handlers import register_exception_handlers


async def test_db_error_becomes_json_503_not_plain_500() -> None:
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/boom")
    async def boom() -> None:
        raise DBAPIError("SELECT 1", None, Exception("permission denied for schema finstar"))

    transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
    async with httpx.AsyncClient(transport=transport, base_url="http://t") as c:
        r = await c.get("/boom")
    assert r.status_code == 503
    assert r.headers["content-type"].startswith("application/json")
    assert r.json()["error"]["code"] == "database_unavailable"
