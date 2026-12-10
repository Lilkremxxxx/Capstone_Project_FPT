from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import Select, select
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
) -> RefreshSession:
    refresh_session = RefreshSession(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=expires_at,
        user_agent=user_agent,
        ip_address=ip_address,
    )
    session.add(refresh_session)
    await session.flush()
    return refresh_session


async def get_refresh_session_by_token_hash(session: AsyncSession, token_hash: str) -> RefreshSession | None:
    return await session.scalar(select(RefreshSession).where(RefreshSession.token_hash == token_hash))


async def revoke_refresh_session(session: AsyncSession, refresh_session: RefreshSession, revoked_at: datetime) -> None:
    refresh_session.revoked_at = revoked_at
    await session.flush()


async def revoke_all_refresh_sessions_for_user(session: AsyncSession, *, user_id: UUID, revoked_at: datetime) -> None:
    sessions = await session.scalars(
        select(RefreshSession).where(
            RefreshSession.user_id == user_id,
            RefreshSession.revoked_at.is_(None),
        )
    )
    for refresh_session in sessions.all():
        refresh_session.revoked_at = revoked_at
    await session.flush()
