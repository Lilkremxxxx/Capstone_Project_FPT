from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import Select, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.models import Permission, RefreshSession, Role, RolePermission, UserRole
from app.modules.users.models import User


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    statement = select(User).where(User.email == email.lower().strip())
    return await session.scalar(statement)


async def get_user_by_id(session: AsyncSession, user_id: UUID) -> User | None:
    statement = select(User).where(User.id == user_id)
    return await session.scalar(statement)


async def create_user(
    session: AsyncSession,
    *,
    email: str,
    password_hash: str,
    full_name: str,
    account_status: str = "active",  # open sign-up since 10/12/2026: new accounts get the normal role right away
) -> User:
    user = User(
        email=email.lower().strip(),
        password_hash=password_hash,
        full_name=full_name.strip(),
        account_status=account_status,
    )
    session.add(user)
    await session.flush()
    return user


async def get_role_by_slug(session: AsyncSession, slug: str) -> Role | None:
    return await session.scalar(select(Role).where(Role.slug == slug))


async def assign_role(session: AsyncSession, *, user_id: UUID, role_id: UUID) -> None:
    session.add(UserRole(user_id=user_id, role_id=role_id))
    await session.flush()


async def list_permissions_for_user(session: AsyncSession, user_id: UUID) -> list[str]:
    statement: Select[tuple[str]] = (
        select(Permission.code)
        .join(RolePermission, RolePermission.permission_id == Permission.id)
        .join(UserRole, UserRole.role_id == RolePermission.role_id)
        .where(UserRole.user_id == user_id)
    )
    rows = await session.execute(statement)
    return sorted({row[0] for row in rows.all()})


async def create_refresh_session(
    session: AsyncSession,
    *,
    user_id: UUID,
    token_hash: str,
    expires_at: datetime,
    user_agent: str | None,
    ip_address: str | None,
    auth_time: datetime | None = None,
) -> RefreshSession:
    refresh_session = RefreshSession(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=expires_at,
        auth_time=auth_time,
        user_agent=user_agent,
        ip_address=ip_address,
    )
    session.add(refresh_session)
    await session.flush()
    return refresh_session


async def get_refresh_session_by_token_hash(
    session: AsyncSession, token_hash: str, *, lock: bool = True
) -> RefreshSession | None:
    query = select(RefreshSession).where(RefreshSession.token_hash == token_hash)
    if lock:  # populate_existing: a row read unlocked a moment ago may have changed meanwhile
        query = query.with_for_update().execution_options(populate_existing=True)
    return await session.scalar(query)


async def revoke_refresh_session(
    session: AsyncSession, refresh_session: RefreshSession, revoked_at: datetime, *, replaced: bool = False
) -> None:
    refresh_session.revoked_at = revoked_at
    if replaced:  # only the refresh rotation says so; logout and the like leave it empty
        refresh_session.replaced_at = revoked_at
    await session.flush()


async def lock_user(session: AsyncSession, user_id: UUID) -> None:
    """Serialise session changes per user: a refresh racing a takeover cannot slip a surviving session in."""
    await session.execute(select(User.id).where(User.id == user_id).with_for_update())


async def revoke_all_refresh_sessions_for_user(session: AsyncSession, *, user_id: UUID, revoked_at: datetime) -> None:
    await lock_user(session, user_id)
    sessions = await session.scalars(
        select(RefreshSession).where(
            RefreshSession.user_id == user_id,
            RefreshSession.revoked_at.is_(None),
        )
    )
    for refresh_session in sessions.all():
        refresh_session.revoked_at = revoked_at
    # A revocation beats any earlier rotation: access tokens of rotated sessions die too, and replaying their
    # refresh cookie is a plain 401, not a theft alarm that would fire again at every later sign-in.
    await session.execute(
        update(RefreshSession)
        .where(RefreshSession.user_id == user_id, RefreshSession.replaced_at.is_not(None))
        .values(replaced_at=None)
    )
    await session.flush()


async def get_refresh_session(session: AsyncSession, session_id: UUID) -> RefreshSession | None:
    return await session.get(RefreshSession, session_id)
