"""Relation graph files behind the DB explorer guard: gzip, ETag/304, per-edge evidence, missing files."""

import json

import pytest
from sqlalchemy import text

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.modules.data import kg
from tests.integration.conftest import _client, _make_user

GRAPH = {"meta": {"frozen": "2026-12-02"}, "nodes": [{"id": "VIC"}, {"id": "VHM"}], "edges": [{"id": "0123456789ab"}]}
EVIDENCE = {"0123456789ab": [{"d": "2026-01-02", "src": "bctc_notes", "mech": "công ty con 66.00%"}]}


@pytest.fixture
def kg_files(tmp_path, monkeypatch):
    (tmp_path / kg.GRAPH).write_text(json.dumps(GRAPH), encoding="utf-8")
    (tmp_path / kg.EVIDENCE).write_text(json.dumps(EVIDENCE, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(get_settings(), "kg_dir", str(tmp_path))
    return tmp_path


async def test_graph_and_evidence(people, kg_files) -> None:
    co = await _client(people["co"])
    r = await co.get("/api/v1/data/kg/graph", headers={"accept-encoding": "gzip"})
    assert r.status_code == 200 and r.headers["content-encoding"] == "gzip" and r.json() == GRAPH
    assert r.headers["cache-control"] == "private, no-cache" and "accept-encoding" in r.headers["vary"].lower()
    etag = r.headers["etag"]
    assert (await co.get("/api/v1/data/kg/graph", headers={"if-none-match": etag})).status_code == 304

    plain = await co.get("/api/v1/data/kg/graph", headers={"accept-encoding": "identity"})
    assert "content-encoding" not in plain.headers and plain.json() == GRAPH

    r = await co.get("/api/v1/data/kg/edges/0123456789ab/evidence")
    assert r.status_code == 200 and r.json() == EVIDENCE["0123456789ab"]
    assert (
        await co.get("/api/v1/data/kg/edges/0123456789ab/evidence", headers={"if-none-match": r.headers["etag"]})
    ).status_code == 304
    assert (await co.get("/api/v1/data/kg/edges/ffffffffffff/evidence")).status_code == 404
    assert (await co.get("/api/v1/data/kg/edges/..%2fx/evidence")).status_code in (404, 422)

    # a new export is picked up without a restart, with a new ETag
    (kg_files / kg.GRAPH).write_text(json.dumps({**GRAPH, "nodes": []}), encoding="utf-8")
    r = await co.get("/api/v1/data/kg/graph", headers={"if-none-match": etag})
    assert r.status_code == 200 and r.json()["nodes"] == [] and r.headers["etag"] != etag


async def test_guard_and_missing_files(people, tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(get_settings(), "kg_dir", str(tmp_path / "empty"))
    owner = await _client(people["owner"])
    r = await owner.get("/api/v1/data/kg/graph")
    assert r.status_code == 404 and r.json()["error"]["code"] == "not_found"

    viewer = await _make_user("viewer", "normal")  # role "Người dùng": graph:read but no ops:read
    try:
        vc = await _client(viewer)
        assert (await vc.get("/api/v1/data/kg/graph")).status_code == 404  # past the guard; the files are missing here
        assert (await vc.get("/api/v1/data/databases")).status_code == 403  # the DB explorer stays team-only
    finally:
        async with SessionLocal() as session:
            await session.execute(text("DELETE FROM app.users WHERE id = :id"), {"id": str(viewer.id)})
            await session.commit()
