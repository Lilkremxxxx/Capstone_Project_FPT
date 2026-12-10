"""Small guards: MLOps writer routes, request-id echo, artifact names, parquet limits, config that fails closed."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from fastapi import Request, UploadFile
from starlette.testclient import TestClient

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.core.rate_limit import _hits, rate_limit
from app.main import app, create_app
from app.modules.mlops import router as mlops_router
from app.modules.mlops.service import save_artifact
from app.workers import mlops as worker

WRITER_PATHS = {
    "/machines/heartbeat", "/experiments", "/runs", "/runs/{run_id}/events", "/runs/{run_id}/finish",
    "/runs/{run_id}/artifacts",
}  # fmt: skip


def test_writer_router_has_the_six_machine_routes() -> None:
    assert {r.path for r in mlops_router.writer_router.routes} == WRITER_PATHS


def test_request_id_is_echoed_only_when_harmless() -> None:
    client = TestClient(app)
    assert client.get("/api/v1/health", headers={"x-request-id": "abc-123"}).headers["x-request-id"] == "abc-123"
    for bad in ("a b\tc", "x" * 65, "<script>"):
        echoed = client.get("/api/v1/health", headers={"x-request-id": bad}).headers["x-request-id"]
        assert echoed != bad and len(echoed) == 36


async def test_dot_only_artifact_names_are_refused(monkeypatch) -> None:
    async def run_exists(*_):
        return object()

    monkeypatch.setattr("app.modules.mlops.service.get_run", run_exists)
    for name in ("..", "."):
        with pytest.raises(AppError) as exc:
            await save_artifact(None, "run", "other", UploadFile(None, filename=name))
        assert exc.value.code == "bad_artifact"


async def test_worker_refuses_oversized_parquet(tmp_path, monkeypatch) -> None:
    path = tmp_path / "preds.parquet"
    pq.write_table(pa.table({"x": list(range(100))}), path, row_group_size=50)

    class Art:
        pass

    art = Art()
    art.path = str(path)
    monkeypatch.setattr(worker, "MAX_ROWS", 99)
    with pytest.raises(ValueError, match="quá lớn"):
        await worker.process(art)
    monkeypatch.setattr(worker, "MAX_ROWS", 10_000)
    monkeypatch.setattr(worker, "MAX_RG_BYTES", 10)
    with pytest.raises(ValueError, match="quá lớn"):
        await worker.process(art)


async def test_rate_limit_ignores_forged_client_ip_header_from_outside() -> None:
    def req(host: str, forged: str) -> Request:
        return Request({"type": "http", "headers": [(b"cf-connecting-ip", forged.encode())], "client": (host, 1)})

    _hits.clear()
    check = rate_limit("fwd", limit=1, window_seconds=60)
    await check(req("203.0.113.9", "1.1.1.1"))
    with pytest.raises(AppError):  # a new forged value does not buy a new bucket
        await check(req("203.0.113.9", "2.2.2.2"))
    await check(req("127.0.0.1", "3.3.3.3"))  # the tunnel: header is trusted
    await check(req("127.0.0.1", "4.4.4.4"))


@pytest.mark.parametrize(
    "change",
    [
        {"secret_key": "change-me"},
        {"secret_key": "short"},
        {"database_url": "postgresql+asyncpg://u:change-me@h/db"},
        {"cookie_secure": False},
    ],
)
def test_weak_config_does_not_start_outside_dev(monkeypatch, change) -> None:
    strong = {"app_env": "production", "secret_key": "k" * 40, "cookie_secure": True}
    patched = get_settings().model_copy(update=strong | change)
    monkeypatch.setattr("app.main.get_settings", lambda: patched)
    with pytest.raises(RuntimeError, match="Refusing to start"):
        create_app()


def _writer_posts(ingest: str) -> set[str]:
    code = (
        "import json; from app.main import create_app; p = create_app().openapi()['paths']; "
        "print(json.dumps([k for k, v in p.items() if '/mlops/' in k and 'post' in v]))"
    )
    env = os.environ | {"MLOPS_INGEST": ingest}
    root = Path(__file__).resolve().parents[2]
    out = subprocess.run([sys.executable, "-c", code], env=env, cwd=root, capture_output=True, text=True, check=True)
    return {p.split("/mlops", 1)[1] for p in json.loads(out.stdout.strip().splitlines()[-1])}


def test_writer_routes_are_absent_from_a_fresh_app_with_ingest_off() -> None:
    assert not (WRITER_PATHS & _writer_posts("false"))
    assert WRITER_PATHS <= _writer_posts("true")  # the same probe sees them when the switch is on


def _status(ingest: str, method: str, path: str, **extra_env: str) -> int:
    code = (
        "from starlette.testclient import TestClient; from app.main import app; "
        f"print(TestClient(app).request({method!r}, {path!r}).status_code)"
    )
    env = os.environ | {"MLOPS_INGEST": ingest} | extra_env
    root = Path(__file__).resolve().parents[2]
    out = subprocess.run([sys.executable, "-c", code], env=env, cwd=root, capture_output=True, text=True, check=True)
    return int(out.stdout.strip().splitlines()[-1])


def test_the_ingest_instance_serves_only_health_and_mlops() -> None:
    api = "/api/v1"
    assert _status("true", "GET", f"{api}/health/live") == 200
    assert _status("true", "POST", f"{api}/mlops/machines/heartbeat") == 401  # writer route, token required
    for method, path in (
        ("POST", "/auth/login"),
        ("POST", "/auth/passkeys/login/options"),
        ("GET", "/market/overview"),
        ("GET", "/admin/users"),
        ("GET", "/data/databases"),
        ("GET", "/users/me"),
    ):
        assert _status("true", method, api + path) in (404, 405), path  # not mounted at all
    # the public instance is the mirror image
    assert _status("false", "POST", f"{api}/auth/passkeys/login/options") == 200
    assert _status("false", "POST", f"{api}/auth/login") == 422  # mounted: rejects the empty body
    assert _status("false", "POST", f"{api}/mlops/machines/heartbeat") in (404, 405)


def test_the_ingest_instance_does_not_serve_the_ui(tmp_path) -> None:
    (tmp_path / "index.html").write_text("<html></html>")
    ui = {"FRONTEND_DIST": str(tmp_path)}
    assert _status("false", "GET", "/", **ui) == 200  # the public instance serves the built UI
    assert _status("true", "GET", "/", **ui) == 404
    assert _status("true", "GET", "/app", **ui) == 404
