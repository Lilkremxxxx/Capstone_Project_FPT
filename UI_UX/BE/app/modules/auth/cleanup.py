"""Housekeeping for login sessions: the refresh_sessions table otherwise only grows."""

from __future__ import annotations

from datetime import timedelta

from sqlalchemy import delete, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import utcnow
from app.modules.auth.models import RefreshSession

KEEP_DAYS = 7  # a revoked or expired session is kept a week for forensics, then dropped


async def purge_sessions(session: AsyncSession) -> int:
    cutoff = utcnow() - timedelta(days=KEEP_DAYS)
    result = await session.execute(
        delete(RefreshSession).where(
            or_(
                RefreshSession.expires_at < cutoff,
                (RefreshSession.revoked_at.is_not(None)) & (RefreshSession.revoked_at < cutoff),
            )
        )
    )
    await session.commit()
    return result.rowcount or 0
