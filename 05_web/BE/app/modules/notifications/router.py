from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.core.rate_limit import hit
from app.core.security import utcnow
from app.db.session import get_session
from app.modules.auth.permissions import get_current_principal
from app.modules.notifications import telegram
from app.modules.notifications.models import Notification, NotificationSetting
from app.modules.notifications.service import CATEGORIES, notify

router = APIRouter()


def _public(n: Notification) -> dict[str, Any]:
    return {
        "id": str(n.id),
        "kind": n.kind,
        "severity": n.severity,
        "title": n.title,
        "body": n.body,
        "created_at": n.created_at,
        "read": n.read_at is not None,
    }


@router.get("")
async def list_notifications(
    unread_only: bool = False,
    limit: int = Query(default=30, ge=1, le=100),
    principal=Depends(get_current_principal),
    session: AsyncSession = Depends(get_session),
) -> dict[str, Any]:
    uid = principal.user.id
    query = select(Notification).where(Notification.user_id == uid)
    if unread_only:
        query = query.where(Notification.read_at.is_(None))
    rows = (await session.scalars(query.order_by(Notification.created_at.desc()).limit(limit))).all()
    unread = await session.scalar(
        select(func.count())
        .select_from(Notification)
        .where(Notification.user_id == uid, Notification.read_at.is_(None))
    )
    return {"unread": unread or 0, "items": [_public(n) for n in rows]}


@router.post("/{notification_id}/read", status_code=204)
async def mark_read(
    notification_id: UUID, principal=Depends(get_current_principal), session: AsyncSession = Depends(get_session)
) -> None:
    await session.execute(
        update(Notification)
        .where(
            Notification.id == notification_id,
            Notification.user_id == principal.user.id,
            Notification.read_at.is_(None),
        )
        .values(read_at=utcnow())
    )
    await session.commit()


@router.post("/read-all", status_code=204)
async def mark_all_read(principal=Depends(get_current_principal), session: AsyncSession = Depends(get_session)) -> None:
    await session.execute(
        update(Notification)
        .where(Notification.user_id == principal.user.id, Notification.read_at.is_(None))
        .values(read_at=utcnow())
    )
    await session.commit()


class SettingsIn(BaseModel):
    muted: list[str] = Field(default_factory=list, max_length=len(CATEGORIES))
    telegram: bool = True


async def _settings_out(session: AsyncSession, user_id: UUID) -> dict[str, Any]:
    row = await session.get(NotificationSetting, user_id)
    return {
        "categories": list(CATEGORIES),
        "muted": row.muted if row else [],
        "telegram": row.telegram if row else True,
        "telegram_configured": telegram.configured(),
    }


@router.get("/settings")
async def get_settings_(principal=Depends(get_current_principal), session: AsyncSession = Depends(get_session)):
    return await _settings_out(session, principal.user.id)


@router.put("/settings")
async def put_settings(
    body: SettingsIn, principal=Depends(get_current_principal), session: AsyncSession = Depends(get_session)
):
    if any(m not in CATEGORIES for m in body.muted):
        raise AppError(code="invalid_category", message="Unknown notification category.", status_code=422)
    row = await session.get(NotificationSetting, principal.user.id)
    if row is None:
        row = NotificationSetting(user_id=principal.user.id)
        session.add(row)
    row.muted, row.telegram = sorted(set(body.muted)), body.telegram
    await session.commit()
    return await _settings_out(session, principal.user.id)


@router.post("/test", status_code=202)
async def send_test(principal=Depends(get_current_principal), session: AsyncSession = Depends(get_session)):
    """Owner-only: a visible test for the bell and, if configured, Telegram."""
    if not principal.user.is_superuser:
        raise AppError(code="permission_denied", message="Only the owner can send a test.", status_code=403)
    hit(f"notif-test:{principal.user.id}", limit=5, window_seconds=60)
    created = await notify(
        session, kind="security.test", severity="info", title="Thông báo thử", body="Dashboard gửi được thông báo.",
        recipients=[principal.user.id],
    )  # fmt: skip
    return {"created": created, "telegram_configured": telegram.configured()}
