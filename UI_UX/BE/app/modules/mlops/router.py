from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from datetime import UTC, datetime
from typing import Any, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, File, Query, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.db.session import SessionLocal, get_session
from app.modules.auth.permissions import get_current_principal, require_permissions
from app.modules.mlops import service
from app.modules.mlops.auth import Writer, get_writer, hash_token, new_token
from app.modules.mlops.models import ApiToken, Prediction
from app.modules.mlops.schemas import EventIn, ExperimentIn, FinishIn, HeartbeatIn, RunIn, TokenIn

writer_router = APIRouter()  # machine pushes (get_writer); mounted only where MLOPS_INGEST=true, see the end of file
internal_router = APIRouter(dependencies=[Depends(require_permissions("ops:read"))])
PING_SECONDS = 20  # Cloudflare drops idle HTTP connections at ~100 s


def _unlock(principal, unlock: bool) -> bool:
    return bool(unlock and principal.user.is_superuser)


# --- writers: GPU machines (token) or the owner -----------------------------------------------------------------


@writer_router.post("/machines/heartbeat")
async def heartbeat(
    body: HeartbeatIn, _: Writer = Depends(get_writer), session: AsyncSession = Depends(get_session)
) -> dict:
    m = await service.heartbeat(session, body)
    return {"name": m.name, "status": m.status}


@writer_router.post("/experiments")
async def create_experiment(
    body: ExperimentIn, _: Writer = Depends(get_writer), session: AsyncSession = Depends(get_session)
) -> dict:
    e = await service.upsert_experiment(session, body)
    return {"id": str(e.id), "name": e.name}


@writer_router.post("/runs", status_code=201)
async def create_run(
    body: RunIn, _: Writer = Depends(get_writer), session: AsyncSession = Depends(get_session)
) -> dict:
    run = await service.create_run(session, body)
    return {"id": str(run.id), "name": run.name, "status": run.status}


@writer_router.post("/runs/{run_id}/events", status_code=201)
async def add_event(
    run_id: UUID, body: EventIn, _: Writer = Depends(get_writer), session: AsyncSession = Depends(get_session)
) -> dict:
    ev = await service.add_event(session, run_id, body)
    return {"id": ev.id}


@writer_router.post("/runs/{run_id}/finish")
async def finish_run(
    run_id: UUID, body: FinishIn, _: Writer = Depends(get_writer), session: AsyncSession = Depends(get_session)
) -> dict:
    run = await service.finish_run(session, run_id, body)
    return {"id": str(run.id), "status": run.status}


@writer_router.post("/runs/{run_id}/artifacts", status_code=201)
async def upload_artifact(
    run_id: UUID,
    file: UploadFile = File(...),
    kind: Literal["preds", "log", "other"] = "preds",
    _: Writer = Depends(get_writer),
    session: AsyncSession = Depends(get_session),
) -> dict:
    art = await service.save_artifact(session, run_id, kind, file)
    return {"id": str(art.id), "filename": art.filename, "sha256": art.sha256, "size": art.size, "status": art.status}


# --- readers: anyone with ops:read --------------------------------------------------------------------------------


@internal_router.get("/machines")
async def machines(_=Depends(get_current_principal), session: AsyncSession = Depends(get_session)) -> list[dict]:
    return await service.machines(session)


@internal_router.get("/experiments")
async def experiments(_=Depends(get_current_principal), session: AsyncSession = Depends(get_session)) -> list[dict]:
    from app.modules.mlops.models import Experiment

    rows = (await session.scalars(select(Experiment).order_by(Experiment.name))).all()
    return [service._d(e, "id", "name", "direction", "encoder", "note", "created_at") for e in rows]


@internal_router.get("/runs")
async def runs(
    experiment: str | None = None, _=Depends(get_current_principal), session: AsyncSession = Depends(get_session)
) -> list[dict]:
    return await service.list_runs(session, experiment)


@internal_router.get("/runs/{run_id}")
async def run_detail(
    run_id: UUID,
    unlock: bool = False,
    principal=Depends(get_current_principal),
    session: AsyncSession = Depends(get_session),
) -> dict:
    return await service.run_detail(session, run_id, unlock=_unlock(principal, unlock))


@internal_router.get("/leaderboard")
async def leaderboard(
    unlock: bool = False, principal=Depends(get_current_principal), session: AsyncSession = Depends(get_session)
) -> list[dict]:
    return await service.leaderboard(session, unlock=_unlock(principal, unlock))


@internal_router.get("/stats")
async def stats(_=Depends(get_current_principal), session: AsyncSession = Depends(get_session)) -> dict:
    return await service.stats(session)


@internal_router.get("/runs/{run_id}/predictions")
async def predictions(
    run_id: UUID,
    ticker: str | None = None,
    date: str | None = None,
    split: str | None = None,
    limit: int = Query(default=200, ge=1, le=2000),
    unlock: bool = False,
    principal=Depends(get_current_principal),
    session: AsyncSession = Depends(get_session),
) -> list[dict[str, Any]]:
    await service.get_run(session, run_id)
    q = select(Prediction).where(Prediction.run_id == run_id)
    if ticker:
        q = q.where(Prediction.ticker == ticker.upper())
    if date:
        q = q.where(Prediction.date == date)
    if split:
        q = q.where(Prediction.split == split)
    if not _unlock(principal, unlock):
        q = q.where(Prediction.split != "test")
    rows = (await session.scalars(q.order_by(Prediction.date.desc(), Prediction.ticker).limit(limit))).all()
    return [
        service._d(
            p,
            "sample_id",
            "ticker",
            "date",
            "split",
            "label_direction",
            "excess_return_5d",
            "p_flat",
            "p_down",
            "p_up",
            "pred_excess",
            "pred_label",
            "explanation",
        )
        for p in rows
    ]


@internal_router.get("/runs/{run_id}/stream")
async def stream(
    run_id: UUID, after: int = 0, _=Depends(get_current_principal), session: AsyncSession = Depends(get_session)
) -> StreamingResponse:
    """SSE of run_events; `data` = one event JSON; a comment ping every 20 s keeps proxies from closing the socket."""
    await service.get_run(session, run_id)

    async def gen() -> AsyncIterator[str]:
        last, idle = after, 0.0
        yield ": connected\n\n"
        while True:
            async with SessionLocal() as s:
                evs = await service.events_after(s, run_id, last)
                run = await s.get(service.Run, run_id)
            for e in evs:
                last = e["id"]
                yield f"id: {e['id']}\nevent: run_event\ndata: {json.dumps(e, ensure_ascii=False)}\n\n"
                idle = 0
            if run is None or (run.status in ("done", "failed") and not evs):
                yield f"event: run_status\ndata: {json.dumps({'status': run.status if run else 'deleted'})}\n\n"
                return
            await asyncio.sleep(2)
            idle += 2
            if idle >= PING_SECONDS:
                yield ": ping\n\n"
                idle = 0

    return StreamingResponse(
        gen(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}
    )


# --- tokens for the PCs: owner only ------------------------------------------------------------------------------


def _owner(principal=Depends(get_current_principal)):
    if not principal.user.is_superuser:
        raise AppError(code="permission_denied", message="Chỉ chủ sở hữu quản lý token.", status_code=403)
    return principal


@internal_router.get("/tokens")
async def list_tokens(_=Depends(_owner), session: AsyncSession = Depends(get_session)) -> list[dict]:
    rows = (await session.scalars(select(ApiToken).order_by(ApiToken.created_at.desc()))).all()
    return [service._d(t, "id", "name", "prefix", "created_at", "last_used_at", "revoked_at") for t in rows]


@internal_router.post("/tokens", status_code=201)
async def create_token(body: TokenIn, principal=Depends(_owner), session: AsyncSession = Depends(get_session)) -> dict:
    raw = new_token()
    t = ApiToken(name=body.name, prefix=raw[:12], token_hash=hash_token(raw), created_by=principal.user.id)
    session.add(t)
    await session.commit()
    return {"id": str(t.id), "name": t.name, "prefix": t.prefix, "token": raw}  # shown once


@internal_router.delete("/tokens/{token_id}", status_code=204)
async def revoke_token(token_id: UUID, _=Depends(_owner), session: AsyncSession = Depends(get_session)) -> None:
    t = await session.get(ApiToken, token_id)
    if t is None:
        raise AppError(code="not_found", message="Không tìm thấy token.", status_code=404)
    t.revoked_at = datetime.now(UTC)
    await session.commit()


router = APIRouter()
router.include_router(internal_router)
# GPU PCs push runs over Tailscale (port 8945, MLOPS_INGEST=true); the public tunnel instance never serves writers,
# so an anonymous upload cannot even reach the token check.
if get_settings().mlops_ingest:
    router.include_router(writer_router)
