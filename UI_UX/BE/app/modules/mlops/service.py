from __future__ import annotations

import hashlib
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import UUID

from fastapi import UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.modules.mlops.models import Experiment, Machine, Run, RunArtifact, RunEvent, RunMetric
from app.modules.mlops.schemas import EventIn, ExperimentIn, FinishIn, HeartbeatIn, RunIn

MAX_ARTIFACT = 200 * 1024 * 1024
_FILENAME = re.compile(r"[^A-Za-z0-9._-]")


def artifact_dir() -> Path:
    return Path(get_settings().capstone_root) / "UI_UX" / "BE" / "data" / "artifacts"


def now() -> datetime:
    return datetime.now(UTC)


async def heartbeat(session: AsyncSession, body: HeartbeatIn) -> Machine:
    m = await session.get(Machine, body.name) or Machine(name=body.name)
    m.gpu, m.vram_gb, m.status, m.info, m.last_heartbeat = body.gpu, body.vram_gb, body.status, body.info, now()
    session.add(m)
    await session.commit()
    return m


async def upsert_experiment(session: AsyncSession, body: ExperimentIn) -> Experiment:
    e = await session.scalar(select(Experiment).where(Experiment.name == body.name)) or Experiment(name=body.name)
    e.direction, e.encoder, e.note = body.direction or e.direction, body.encoder or e.encoder, body.note or e.note
    session.add(e)
    await session.commit()
    return e


async def create_run(session: AsyncSession, body: RunIn) -> Run:
    exp = await upsert_experiment(session, ExperimentIn(name=body.experiment))
    run = Run(
        experiment_id=exp.id,
        name=body.name,
        machine=body.machine,
        status="running",
        params_count=body.params_count,
        vram_gb=body.vram_gb,
        config=body.config,
        started_at=now(),
    )
    session.add(run)
    if body.machine:
        m = await session.get(Machine, body.machine) or Machine(name=body.machine)
        m.status, m.last_heartbeat = "training", now()
        session.add(m)
    await session.commit()
    return run


async def get_run(session: AsyncSession, run_id: UUID) -> Run:
    run = await session.get(Run, run_id)
    if run is None:
        raise AppError(code="run_not_found", message="Không tìm thấy run.", status_code=404)
    return run


async def add_event(session: AsyncSession, run_id: UUID, body: EventIn) -> RunEvent:
    await get_run(session, run_id)
    ev = RunEvent(run_id=run_id, ts=now(), epoch=body.epoch, step=body.step, metrics=body.metrics, message=body.message)
    session.add(ev)
    await session.commit()
    return ev


async def finish_run(session: AsyncSession, run_id: UUID, body: FinishIn) -> Run:
    run = await get_run(session, run_id)
    run.status, run.finished_at = body.status, now()
    for k in ("train_seconds", "vram_gb", "params_count"):
        if getattr(body, k) is not None:
            setattr(run, k, getattr(body, k))
    if run.machine and (m := await session.get(Machine, run.machine)):
        m.status = "idle"
    await session.commit()
    return run


async def save_artifact(session: AsyncSession, run_id: UUID, kind: str, file: UploadFile) -> RunArtifact:
    """Stream the upload to disk in 1 MB chunks (the API process never holds the file), queue it for the worker."""
    await get_run(session, run_id)
    name = _FILENAME.sub("_", file.filename or "artifact")[:200]
    if not name.strip("."):  # "." / ".." would resolve to the directory itself
        raise AppError(code="bad_artifact", message="Tên file không hợp lệ.", status_code=422)
    if kind == "preds" and not name.endswith(".parquet"):
        raise AppError(code="bad_artifact", message="preds phải là file .parquet", status_code=422)
    d = artifact_dir() / str(run_id)
    d.mkdir(parents=True, exist_ok=True)
    path = d / name
    h, size = hashlib.sha256(), 0
    with path.open("wb") as out:
        while chunk := await file.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_ARTIFACT:
                out.close()
                path.unlink(missing_ok=True)
                raise AppError(code="artifact_too_large", message="Artifact tối đa 200 MB.", status_code=413)
            h.update(chunk)
            out.write(chunk)
    art = RunArtifact(run_id=run_id, kind=kind, filename=name, path=str(path), sha256=h.hexdigest(), size=size)
    session.add(art)
    await session.commit()
    return art


def _d(obj: Any, *fields: str) -> dict[str, Any]:
    out = {}
    for f in fields:
        v = getattr(obj, f)
        out[f] = v.isoformat() if isinstance(v, datetime) else str(v) if isinstance(v, UUID) else v
    return out


RUN_FIELDS = (
    "id",
    "experiment_id",
    "name",
    "machine",
    "status",
    "params_count",
    "vram_gb",
    "train_seconds",
    "config",
    "started_at",
    "finished_at",
    "created_at",
)


def run_out(run: Run, exp: Experiment | None = None) -> dict[str, Any]:
    d = _d(run, *RUN_FIELDS)
    d["experiment"] = _d(exp, "name", "direction", "encoder") if exp else None
    return d


async def list_runs(session: AsyncSession, experiment: str | None = None, limit: int = 100) -> list[dict[str, Any]]:
    q = (
        select(Run, Experiment)
        .join(Experiment, Experiment.id == Run.experiment_id)
        .order_by(Run.created_at.desc())
        .limit(limit)
    )
    if experiment:
        q = q.where(Experiment.name == experiment)
    return [run_out(r, e) for r, e in (await session.execute(q)).all()]


def visible_metrics(rows: list[RunMetric], *, unlock: bool) -> list[dict[str, Any]]:
    """The test split is scored once at the end (WORK_SPLIT_V2 §5): hidden unless the owner unlocks it."""
    return [
        _d(m, "split", "n", "mcc", "macro_f1", "ic", "ci", "confusion", "computed_at")
        for m in rows
        if unlock or m.split != "test"
    ]


async def run_detail(session: AsyncSession, run_id: UUID, *, unlock: bool, events: int = 500) -> dict[str, Any]:
    run = await get_run(session, run_id)
    exp = await session.get(Experiment, run.experiment_id)
    evs = (
        await session.scalars(
            select(RunEvent).where(RunEvent.run_id == run_id).order_by(RunEvent.id.desc()).limit(events)
        )
    ).all()
    arts = (
        await session.scalars(select(RunArtifact).where(RunArtifact.run_id == run_id).order_by(RunArtifact.created_at))
    ).all()
    mets = (await session.scalars(select(RunMetric).where(RunMetric.run_id == run_id))).all()
    return run_out(run, exp) | {
        "events": [_d(e, "id", "ts", "epoch", "step", "metrics", "message") for e in reversed(evs)],
        "artifacts": [
            _d(a, "id", "kind", "filename", "sha256", "size", "rows", "status", "error", "created_at") for a in arts
        ],
        "metrics": visible_metrics(mets, unlock=unlock),
    }


async def leaderboard(session: AsyncSession, *, unlock: bool) -> list[dict[str, Any]]:
    rows = (
        await session.execute(
            select(Run, Experiment).join(Experiment, Experiment.id == Run.experiment_id).order_by(Run.created_at.desc())
        )
    ).all()
    mets = (await session.scalars(select(RunMetric))).all()
    by_run: dict[UUID, list[RunMetric]] = {}
    for m in mets:
        by_run.setdefault(m.run_id, []).append(m)
    out = []
    for run, exp in rows:
        vis = visible_metrics(by_run.get(run.id, []), unlock=unlock)
        val = next((m for m in vis if m["split"] == "val"), None)
        out.append(run_out(run, exp) | {"metrics": vis, "val": val})
    out.sort(key=lambda r: (r["val"] or {}).get("mcc") or -9, reverse=True)
    return out


async def events_after(session: AsyncSession, run_id: UUID, after_id: int) -> list[dict[str, Any]]:
    evs = (
        await session.scalars(
            select(RunEvent).where(RunEvent.run_id == run_id, RunEvent.id > after_id).order_by(RunEvent.id).limit(200)
        )
    ).all()
    return [_d(e, "id", "ts", "epoch", "step", "metrics", "message") for e in evs]


async def machines(session: AsyncSession) -> list[dict[str, Any]]:
    rows = (await session.scalars(select(Machine).order_by(Machine.name))).all()
    cutoff = now().timestamp() - 180
    return [
        _d(m, "name", "gpu", "vram_gb", "status", "info", "last_heartbeat")
        | {"online": bool(m.last_heartbeat and m.last_heartbeat.timestamp() > cutoff)}
        for m in rows
    ]


async def stats(session: AsyncSession) -> dict[str, Any]:
    running = await session.scalar(select(func.count()).select_from(Run).where(Run.status == "running"))
    total = await session.scalar(select(func.count()).select_from(Run))
    return {"runs_total": total, "runs_running": running}
