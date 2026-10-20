from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.admin.models import AuditLog, Grant
from app.modules.auth.models import RefreshSession, Role, UserRole
from app.modules.users.models import User


async def build_stats(session: AsyncSession) -> dict[str, int]:
    total_users = int(await session.scalar(select(func.count()).select_from(User)) or 0)
    pending_users = int(
        await session.scalar(select(func.count()).select_from(User).where(User.account_status == "pending")) or 0
    )
    active_refresh_sessions = int(
        await session.scalar(
            select(func.count()).select_from(RefreshSession).where(RefreshSession.revoked_at.is_(None))
        )
        or 0
    )
    return {
        "total_users": total_users,
        "pending_users": pending_users,
        "active_refresh_sessions": active_refresh_sessions,
    }


async def list_recent_audit_logs(session: AsyncSession, *, limit: int) -> list[AuditLog]:
    rows = await session.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit))
    return list(rows.all())


async def create_audit_log(
    session: AsyncSession,
    *,
    actor_user_id: UUID | None,
    event_type: str,
    target_type: str,
    target_id: str | None,
    payload: dict[str, object],
) -> AuditLog:
    row = AuditLog(
        actor_user_id=actor_user_id,
        event_type=event_type,
        target_type=target_type,
        target_id=target_id,
        payload=payload,
    )
    session.add(row)
    await session.flush()
    return row


async def list_users_with_role(session: AsyncSession, *, status: str | None) -> list[tuple[User, str]]:
    statement = (
        select(User, func.coalesce(Role.slug, "normal"))
        .outerjoin(UserRole, UserRole.user_id == User.id)
        .outerjoin(Role, Role.id == UserRole.role_id)
        .order_by(User.created_at.desc())
    )
    if status:
        statement = statement.where(User.account_status == status)
    rows = await session.execute(statement)
    return [(user, slug) for user, slug in rows.all()]


async def get_user_with_role(session: AsyncSession, user_id: UUID) -> tuple[User, str] | None:
    row = (
        await session.execute(
            select(User, func.coalesce(Role.slug, "normal"))
            .outerjoin(UserRole, UserRole.user_id == User.id)
            .outerjoin(Role, Role.id == UserRole.role_id)
            .where(User.id == user_id)
        )
    ).first()
    return (row[0], row[1]) if row else None


async def set_user_role(session: AsyncSession, *, user_id: UUID, role_slug: str) -> None:
    role = await session.scalar(select(Role).where(Role.slug == role_slug))
    if role is None:
        raise LookupError(role_slug)
    await session.execute(delete(UserRole).where(UserRole.user_id == user_id))
    session.add(UserRole(user_id=user_id, role_id=role.id))
    await session.flush()


async def list_grants(session: AsyncSession, user_id: UUID) -> list[Grant]:
    rows = await session.scalars(select(Grant).where(Grant.user_id == user_id).order_by(Grant.created_at))
    return list(rows.all())


async def get_grant(session: AsyncSession, grant_id: UUID) -> Grant | None:
    return await session.scalar(select(Grant).where(Grant.id == grant_id))


async def find_grant(session: AsyncSession, *, user_id: UUID, resource_type: str, resource_ref: str) -> Grant | None:
    return await session.scalar(
        select(Grant).where(
            Grant.user_id == user_id, Grant.resource_type == resource_type, Grant.resource_ref == resource_ref
        )
    )


async def remove_grant(session: AsyncSession, grant: Grant) -> None:
    await session.delete(grant)
    await session.flush()
