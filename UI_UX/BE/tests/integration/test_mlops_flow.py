"""Token → run → events → fake preds parquet → worker scores it → leaderboard hides test unless owner unlocks."""

import tempfile
from pathlib import Path

import httpx
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from sklearn.metrics import f1_score, matthews_corrcoef
from sqlalchemy import text

from app.core.config import get_settings
from app.db.fincap import fincap_engine
from app.db.session import SessionLocal
from app.main import app
from app.modules.mlops.router import writer_router
from app.workers.mlops import process_one
from tests.integration.conftest import _client


@pytest.fixture(autouse=True, scope="module")
def _writer_routes():
    """The test app is the public instance, which has no writer routes: mount them for this module only."""
    before = list(app.router.routes)
    app.include_router(writer_router, prefix="/api/v1/mlops")
    yield
    app.router.routes[:] = before


pytestmark = pytest.mark.skipif(not get_settings().fincap_database_url, reason="FINCAP_DATABASE_URL not set")


async def fake_preds(n: int = 1500, seed: int = 0) -> tuple[Path, dict]:
    """val + test rows from the real ground truth, with an injected signal so metrics are clearly non-zero."""
    async with fincap_engine.connect() as conn:
        rows = (
            await conn.execute(
                text(
                    "(SELECT sample_id, split, label_direction, excess_return_5d FROM finstar_gt.ground_truth_final "
                    " WHERE split = 'val' AND label_direction IS NOT NULL ORDER BY date, ticker LIMIT :n) UNION ALL "
                    "(SELECT sample_id, split, label_direction, excess_return_5d FROM finstar_gt.ground_truth_final "
                    " WHERE split = 'test' AND label_direction IS NOT NULL ORDER BY date, ticker LIMIT :n)"
                ),
                {"n": n // 2},
            )
        ).all()
    rng = np.random.default_rng(seed)
    y = np.array([r.label_direction for r in rows])
    guess = np.where(rng.random(len(y)) < 0.55, y, rng.choice([-1, 0, 1], len(y)))
    probs = np.full((len(y), 3), 0.15)
    probs[np.arange(len(y)), (guess + 1)] = 0.7  # label -1 -> col 0 (p_flat), 0 -> col 1 (p_down), 1 -> col 2 (p_up)
    ex = np.array([r.excess_return_5d if r.excess_return_5d is not None else 0.0 for r in rows])
    pe = ex * 0.4 + rng.normal(scale=0.02, size=len(y))
    tbl = pa.table(
        {
            "sample_id": [r.sample_id for r in rows],
            "p_flat": probs[:, 0],
            "p_down": probs[:, 1],
            "p_up": probs[:, 2],
            "pred_excess": pe,
            "explanation": ["giả lập"] * len(y),
        }
    )
    path = Path(tempfile.mkdtemp()) / "preds_fake.parquet"
    pq.write_table(tbl, path, row_group_size=400)
    expected = {}
    for split in ("val", "test"):
        m = np.array([r.split == split for r in rows])
        expected[split] = {
            "mcc": matthews_corrcoef(y[m], guess[m]),
            "macro_f1": f1_score(y[m], guess[m], average="macro"),
            "n": int(m.sum()),
        }
    return path, expected


async def test_full_flow(people) -> None:
    owner = await _client(people["owner"])
    member = await _client(people["member"])
    assert (await member.post("/api/v1/mlops/tokens", json={"name": "x"})).status_code == 403
    tok = (await owner.post("/api/v1/mlops/tokens", json={"name": "PC1"})).json()
    assert tok["token"].startswith("fst_")

    pc = httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
        headers={"authorization": f"Bearer {tok['token']}"},
        timeout=120,
    )
    assert (
        await pc.post("/api/v1/mlops/machines/heartbeat", json={"name": "PC1", "gpu": "RTX 4090", "vram_gb": 24})
    ).status_code == 200
    run = (
        await pc.post(
            "/api/v1/mlops/runs",
            json={"experiment": "T1+", "name": "fake_run", "machine": "PC1", "config": {"lr": 1e-4}},
        )
    ).json()
    rid = run["id"]
    for ep in range(3):
        assert (
            await pc.post(f"/api/v1/mlops/runs/{rid}/events", json={"epoch": ep, "metrics": {"loss": 1 - ep * 0.2}})
        ).status_code == 201

    path, expected = await fake_preds()
    with path.open("rb") as fh:
        r = await pc.post(
            f"/api/v1/mlops/runs/{rid}/artifacts?kind=preds",
            files={"file": ("preds_fake.parquet", fh, "application/octet-stream")},
        )
    assert r.status_code == 201 and r.json()["status"] == "queued"
    assert (
        await pc.post(f"/api/v1/mlops/runs/{rid}/finish", json={"status": "done", "train_seconds": 12.5})
    ).status_code == 200

    assert await process_one() is True  # the worker scores it

    detail = (await owner.get(f"/api/v1/mlops/runs/{rid}?unlock=1")).json()
    assert detail["status"] == "done" and len(detail["events"]) == 3 and detail["artifacts"][0]["status"] == "done", (
        detail["artifacts"]
    )
    by_split = {m["split"]: m for m in detail["metrics"]}
    for split in ("val", "test"):
        assert abs(by_split[split]["mcc"] - expected[split]["mcc"]) < 1e-9
        assert abs(by_split[split]["macro_f1"] - expected[split]["macro_f1"]) < 1e-9
        assert (
            by_split[split]["n"] == expected[split]["n"] and by_split[split]["ci"]["mcc"][0] <= by_split[split]["mcc"]
        )
        assert by_split[split]["ic"] > 0.3

    # test split locked for members and for the owner without unlock
    assert {m["split"] for m in (await member.get(f"/api/v1/mlops/runs/{rid}")).json()["metrics"]} == {"val"}
    lb = (await owner.get("/api/v1/mlops/leaderboard")).json()
    assert all(m["split"] != "test" for row in lb for m in row["metrics"]) and lb[0]["val"]["mcc"] is not None
    preds = (await member.get(f"/api/v1/mlops/runs/{rid}/predictions?limit=2000")).json()
    assert preds and all(p["split"] == "val" for p in preds) and preds[0]["pred_label"] in (-1, 0, 1)

    # machines + revoke
    assert (await member.get("/api/v1/mlops/machines")).json()[0]["online"] is True
    assert (await owner.delete(f"/api/v1/mlops/tokens/{tok['id']}")).status_code == 204
    assert (await pc.post("/api/v1/mlops/machines/heartbeat", json={"name": "PC1"})).status_code == 401

    async with SessionLocal() as s:
        await s.execute(text("DELETE FROM mlops.runs WHERE id = :id"), {"id": rid})
        await s.execute(text("DELETE FROM mlops.experiments WHERE name = 'T1+'"))
        await s.execute(text("DELETE FROM mlops.machines WHERE name = 'PC1'"))
        await s.commit()


async def test_bad_artifact_is_marked_failed(people) -> None:
    owner = await _client(people["owner"])
    rid = (await owner.post("/api/v1/mlops/runs", json={"experiment": "T0", "name": "bad"})).json()["id"]
    path = Path(tempfile.mkdtemp()) / "preds_bad.parquet"
    pq.write_table(pa.table({"sample_id": ["x"], "p_up": [1.0]}), path)
    with path.open("rb") as fh:
        assert (
            await owner.post(f"/api/v1/mlops/runs/{rid}/artifacts", files={"file": ("preds_bad.parquet", fh)})
        ).status_code == 201
    assert await process_one() is True
    art = (await owner.get(f"/api/v1/mlops/runs/{rid}")).json()["artifacts"][0]
    assert art["status"] == "failed" and "thiếu cột" in art["error"]
    async with SessionLocal() as s:
        await s.execute(text("DELETE FROM mlops.runs WHERE id = :id"), {"id": rid})
        await s.execute(text("DELETE FROM mlops.experiments WHERE name = 'T0'"))
        await s.commit()
