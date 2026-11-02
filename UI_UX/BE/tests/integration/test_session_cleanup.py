"""Audit L2: old refresh sessions are purged, live ones are not."""

from datetime import timedelta

from sqlalchemy import select

from app.core.security import hash_refresh_token, utcnow
from app.db.session import SessionLocal
from app.modules.auth.cleanup import purge_sessions
from app.modules.auth.models import RefreshSession


async def test_only_old_expired_or_revoked_sessions_are_dropped(people) -> None:  # noqa: F811
    uid, now = people["member"].id, utcnow()

    def row(tag, *, expires, revoked=None):
        return RefreshSession(user_id=uid, token_hash=hash_refresh_token(tag), expires_at=expires, revoked_at=revoked)

    async with SessionLocal() as session:
        session.add_all(
            [
                row("live", expires=now + timedelta(days=20)),
                row("revoked-recently", expires=now + timedelta(days=20), revoked=now - timedelta(days=1)),
                row("revoked-long-ago", expires=now + timedelta(days=20), revoked=now - timedelta(days=9)),
                row("expired-long-ago", expires=now - timedelta(days=9)),
                row("expired-yesterday", expires=now - timedelta(days=1)),
            ]
        )
        await session.commit()
        removed = await purge_sessions(session)
        kept = {
            r.token_hash for r in (await session.scalars(select(RefreshSession).where(RefreshSession.user_id == uid)))
        }
    assert removed >= 2
    assert kept == {hash_refresh_token(t) for t in ("live", "revoked-recently", "expired-yesterday")}
