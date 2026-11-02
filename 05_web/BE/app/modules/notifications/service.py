"""Create notifications for the people who administer the machine, with a cooldown so a flapping alarm cannot spam."""

from __future__ import annotations

import time
from datetime import timedelta
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import utcnow
from app.modules.auth.models import Role, UserRole
from app.modules.notifications import telegram
from app.modules.notifications.models import Notification, NotificationSetting
from app.modules.users.models import User

CATEGORIES = ("resource", "service", "container", "security", "script", "knowledge")
ICON = {"info": "ℹ️", "warn": "⚠️", "critical": "🔴"}


async def admin_ids(session: AsyncSession) -> list[UUID]:
    """Active owner, admin and co-admin accounts: the people who may see machine-level alerts."""
    rows = await session.scalars(
        select(User.id)
        .outerjoin(UserRole, UserRole.user_id == User.id)
        .outerjoin(Role, Role.id == UserRole.role_id)
        .where(User.account_status == "active", or_(User.is_superuser.is_(True), Role.slug.in_(("admin", "co_admin"))))
        .distinct()
    )
    return list(rows)


async def notify(
    session: AsyncSession,
    *,
    kind: str,
    severity: str,
    title: str,
    body: str = "",
    dedupe_key: str | None = None,
    cooldown_seconds: int | None = None,
    recipients: list[UUID] | None = None,
    telegram_key: str | None = None,
) -> int:
    """Store one row per recipient (minus those who muted the category), then ping Telegram once.

    Returns how many rows were created; 0 means it was a duplicate inside the cooldown.
    """
    cooldown = cooldown_seconds if cooldown_seconds is not None else get_settings().notification_cooldown_seconds
    if dedupe_key:
        since = utcnow() - timedelta(seconds=cooldown)
        recent = await session.scalar(
            select(Notification.id)
            .where(Notification.dedupe_key == dedupe_key, Notification.created_at > since)
            .limit(1)
        )
        if recent is not None:
            return 0
    ids = recipients if recipients is not None else await admin_ids(session)
    settings = {
        s.user_id: s
        for s in await session.scalars(select(NotificationSetting).where(NotificationSetting.user_id.in_(ids)))
    }
    category = kind.split(".", 1)[0]
    wanted = [uid for uid in ids if category not in (settings[uid].muted if uid in settings else [])]
    for uid in wanted:
        session.add(
            Notification(user_id=uid, kind=kind, severity=severity, title=title[:200], body=body, dedupe_key=dedupe_key)
        )
    await session.commit()
    if any(settings[uid].telegram if uid in settings else True for uid in wanted):
        await telegram.send(
            f"{ICON.get(severity, '')} {title}\n{body}".strip(), critical=severity == "critical", key=telegram_key
        )
    return len(wanted)


# shortcut: per-process failed-login memory, resets on restart; enough to catch a burst against one account.
_failed: dict[str, list[float]] = {}


async def note_failed_login(session: AsyncSession, email: str, ip: str | None) -> None:
    """Alert the admins when one account collects 5 failed logins in 10 minutes."""
    now = time.monotonic()
    if len(_failed) > 1000:  # keys are attacker-chosen; forget the ones that have gone quiet
        for key in [k for k, v in _failed.items() if now - v[-1] > 600]:
            del _failed[key]
    recent = [t for t in _failed.get(email.lower(), []) if now - t < 600] + [now]
    _failed[email.lower()] = recent
    if len(recent) >= 5:
        await notify(
            session, kind="security.bruteforce", severity="warn", title=f"Nhiều lần đăng nhập sai: {email}",
            body=f"{len(recent)} lần trong 10 phút" + (f", gần nhất từ {ip}." if ip else "."),
            dedupe_key=f"bruteforce:{email.lower()}", cooldown_seconds=3600, telegram_key="bruteforce",
        )  # fmt: skip
