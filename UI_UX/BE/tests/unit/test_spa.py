"""Serving the built UI from the backend: caching, client-side routing fallback, no escape from the build folder."""

import httpx
import pytest

from app import main
from app.core.config import get_settings


@pytest.fixture
def dist(tmp_path):
    root = tmp_path / "dist"
    (root / "assets").mkdir(parents=True)
    (root / "index.html").write_text("<!doctype html><title>Linux Dashboard</title>")
    (root / "assets" / "app-abc123.js").write_text("console.log(1)")
    (root / "favicon.svg").write_text("<svg/>")
    (tmp_path / "secret.env").write_text("SECRET=1")  # next to the build, not inside it
    return root


def client(monkeypatch, **update):
    patched = get_settings().model_copy(update=update)
    monkeypatch.setattr(main, "get_settings", lambda: patched)
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=main.create_app()), base_url="http://test")


async def test_index_assets_and_client_routes(monkeypatch, dist) -> None:
    async with client(monkeypatch, frontend_dist=str(dist)) as c:
        index = await c.get("/")
        assert index.status_code == 200 and "Linux Dashboard" in index.text
        assert index.headers["cache-control"] == "no-cache"  # a new build shows up on the next visit

        asset = await c.get("/assets/app-abc123.js")
        assert asset.status_code == 200 and "immutable" in asset.headers["cache-control"]

        route = await c.get("/app/admin")  # a client-side route
        assert route.status_code == 200 and "Linux Dashboard" in route.text
        assert (await c.get("/favicon.svg")).text == "<svg/>"
        assert (await c.get("/assets/missing.js")).status_code == 404  # a missing hashed file is a 404, not the app


async def test_api_stays_json_and_the_build_folder_is_a_wall(monkeypatch, dist) -> None:
    async with client(monkeypatch, frontend_dist=str(dist)) as c:
        unknown = await c.get("/api/v1/does-not-exist")
        assert unknown.status_code == 404 and unknown.json()["error"]["code"] == "not_found"  # not the HTML app
        assert (await c.get("/api/v1/health/live")).status_code == 200  # real routes are not shadowed
        for attempt in ("/..%2fsecret.env", "/%2e%2e/secret.env", "/assets/..%2f..%2fsecret.env", "//etc/passwd"):
            response = await c.get(attempt)
            assert "SECRET=1" not in response.text and "root:" not in response.text, attempt


async def test_csp_allows_what_the_react_app_needs_and_nothing_from_outside(monkeypatch, dist) -> None:
    async with client(monkeypatch, frontend_dist=str(dist)) as c:
        csp = (await c.get("/")).headers["content-security-policy"]
    assert "script-src 'self'" in csp and "'unsafe-eval'" not in csp  # no inline or eval scripts
    assert "style-src 'self' 'unsafe-inline'" in csp  # framer-motion and Radix set inline style attributes
    assert "img-src 'self' data: blob:" in csp  # the 2FA QR code is a data: image
    assert "connect-src 'self'" in csp and "frame-ancestors 'none'" in csp and "http" not in csp


async def test_development_has_no_ui_and_production_has_no_api_docs(monkeypatch, dist) -> None:
    async with client(monkeypatch, frontend_dist=None, app_env="development") as c:
        assert (await c.get("/")).status_code == 404  # API only: the Vite dev server serves the UI
        assert (await c.get("/api/v1/docs")).status_code == 200
        assert "strict-transport-security" not in (await c.get("/api/v1/docs")).headers  # plain http in development
    async with client(
        monkeypatch, frontend_dist=str(dist), app_env="production", secret_key="x" * 40, cookie_secure=True
    ) as c:
        assert (await c.get("/api/v1/docs")).status_code == 404
        assert (await c.get("/api/v1/openapi.json")).status_code == 404
        assert "max-age=31536000" in (await c.get("/")).headers["strict-transport-security"]


async def test_audit_l1_the_panel_asks_crawlers_to_stay_away(monkeypatch, dist) -> None:
    async with client(monkeypatch, frontend_dist=str(dist)) as c:
        assert "noindex" in (await c.get("/")).headers["x-robots-tag"]
        assert "noindex" in (await c.get("/api/v1/health/live")).headers["x-robots-tag"]
