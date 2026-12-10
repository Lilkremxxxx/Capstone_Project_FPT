from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.core.security import utcnow
from app.modules.admin import repository
from app.modules.admin.models import Grant
from app.modules.admin.policy import (
    Actor,
    ensure_can_assign_role,
    ensure_can_grant_access,
    ensure_can_manage,
    ensure_can_set_destructive,
    normalize_resource_ref,
)
from app.modules.admin.schemas import AdminUserOut, GrantCreate, GrantPatch, UserPatch
from app.modules.auth import repository as auth_repository
from app.modules.users.models import User


async def get_admin_stats(session: AsyncSession) -> dict[str, int]:
    return await repository.build_stats(session)


async def get_recent_audit_logs(session: AsyncSession, *, limit: int = 20):
    return await repository.list_recent_audit_logs(session, limit=limit)


async def write_audit_log(
    session: AsyncSession,
    *,
    actor_user_id: UUID | None,
    event_type: str,
    target_type: str,
    target_id: str | None,
    payload: dict[str, object],
) -> None:
    await repository.create_audit_log(
        session,
        actor_user_id=actor_user_id,
        event_type=event_type,
        target_type=target_type,
        target_id=target_id,
        payload=payload,
    )
    await session.commit()


def _user_out(user: User, role: str) -> AdminUserOut:
    return AdminUserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        account_status=user.account_status,
        role="admin" if user.is_superuser else role,
        is_superuser=user.is_superuser,
        totp_enabled=user.totp_enabled,
        email_verified=user.email_verified,
        created_at=user.created_at,
    )


async def _actor_for(session: AsyncSession, user: User) -> Actor:
    found = await repository.get_user_with_role(session, user.id)
    return Actor(is_superuser=user.is_superuser, role=found[1] if found else "normal")


async def _load_target(session: AsyncSession, user_id: UUID) -> tuple[User, str]:
    found = await repository.get_user_with_role(session, user_id)
    if found is None:
        raise AppError(code="user_not_found", message="User was not found.", status_code=404)
    return found


async def list_users(session: AsyncSession, *, status: str | None) -> list[AdminUserOut]:
    return [_user_out(user, role) for user, role in await repository.list_users_with_role(session, status=status)]


async def update_user(session: AsyncSession, *, actor_user: User, user_id: UUID, patch: UserPatch) -> AdminUserOut:
    actor = await _actor_for(session, actor_user)
    target, target_role = await _load_target(session, user_id)
    ensure_can_manage(actor, Actor(is_superuser=target.is_superuser, role=target_role))

    changes: dict[str, object] = {}
    if patch.role is not None and patch.role != target_role:
        ensure_can_assign_role(actor, patch.role)
        await repository.set_user_role(session, user_id=target.id, role_slug=patch.role)
        changes["role"] = {"from": target_role, "to": patch.role}
        await auth_repository.revoke_all_refresh_sessions_for_user(session, user_id=target.id, revoked_at=utcnow())
        target_role = patch.role
    if patch.account_status is not None and patch.account_status != target.account_status:
        changes["account_status"] = {"from": target.account_status, "to": patch.account_status}
        target.account_status = patch.account_status
        if patch.account_status == "disabled":
            await auth_repository.revoke_all_refresh_sessions_for_user(session, user_id=target.id, revoked_at=utcnow())

    if changes:
        await repository.create_audit_log(
            session,
            actor_user_id=actor_user.id,
            event_type="admin.user.update",
            target_type="user",
            target_id=str(target.id),
            payload={"email": target.email, "changes": changes},
        )
    await session.commit()
    return _user_out(target, target_role)


async def list_user_grants(session: AsyncSession, *, actor_user: User, user_id: UUID) -> list[Grant]:
    actor = await _actor_for(session, actor_user)
    target, target_role = await _load_target(session, user_id)
    ensure_can_manage(actor, Actor(is_superuser=target.is_superuser, role=target_role))
    return await repository.list_grants(session, user_id)


def _check_expiry(expires_at: datetime | None) -> datetime | None:
    if expires_at is None:
        return None
    aware = expires_at if expires_at.tzinfo else expires_at.replace(tzinfo=UTC)
    if aware <= utcnow():
        raise AppError(code="invalid_expiry", message="Expiry must be in the future.", status_code=422)
    return aware


async def create_grant(session: AsyncSession, *, actor_user: User, user_id: UUID, payload: GrantCreate) -> Grant:
    actor = await _actor_for(session, actor_user)
    target, target_role = await _load_target(session, user_id)
    ensure_can_manage(actor, Actor(is_superuser=target.is_superuser, role=target_role))
    ensure_can_set_destructive(actor, payload.allow_destructive)
    ensure_can_grant_access(actor, payload.access)
    ref = normalize_resource_ref(payload.resource_type, payload.resource_ref)
    expires_at = _check_expiry(payload.expires_at)

    if await repository.find_grant(session, user_id=target.id, resource_type=payload.resource_type, resource_ref=ref):
        raise AppError(code="grant_exists", message="This user already has a grant for that resource.", status_code=409)

    grant = Grant(
        user_id=target.id,
        resource_type=payload.resource_type,
        resource_ref=ref,
        access=payload.access,
        allow_destructive=payload.allow_destructive,
        expires_at=expires_at,
        created_by=actor_user.id,
    )
    session.add(grant)
    await session.flush()
    await repository.create_audit_log(
        session,
        actor_user_id=actor_user.id,
        event_type="admin.grant.create",
        target_type="user",
        target_id=str(target.id),
        payload={
            "email": target.email,
            "resource": f"{payload.resource_type}:{ref}",
            "access": payload.access,
            "allow_destructive": payload.allow_destructive,
        },
    )
    await session.commit()
    return grant


async def _load_grant_for_manage(session: AsyncSession, actor_user: User, grant_id: UUID) -> tuple[Actor, Grant, User]:
    grant = await repository.get_grant(session, grant_id)
    if grant is None:
        raise AppError(code="grant_not_found", message="Grant was not found.", status_code=404)
    actor = await _actor_for(session, actor_user)
    target, target_role = await _load_target(session, grant.user_id)
    ensure_can_manage(actor, Actor(is_superuser=target.is_superuser, role=target_role))
    return actor, grant, target


async def update_grant(session: AsyncSession, *, actor_user: User, grant_id: UUID, patch: GrantPatch) -> Grant:
    actor, grant, target = await _load_grant_for_manage(session, actor_user, grant_id)
    changes: dict[str, object] = {}
    if patch.allow_destructive is not None and patch.allow_destructive != grant.allow_destructive:
        ensure_can_set_destructive(actor, patch.allow_destructive)
        changes["allow_destructive"] = patch.allow_destructive
        grant.allow_destructive = patch.allow_destructive
    if patch.access is not None and patch.access != grant.access:
        ensure_can_grant_access(actor, patch.access)
        changes["access"] = patch.access
        grant.access = patch.access
    if patch.clear_expiry:
        changes["expires_at"] = None
        grant.expires_at = None
    elif patch.expires_at is not None:
        grant.expires_at = _check_expiry(patch.expires_at)
        changes["expires_at"] = grant.expires_at.isoformat() if grant.expires_at else None
    if changes:
        await repository.create_audit_log(
            session,
            actor_user_id=actor_user.id,
            event_type="admin.grant.update",
            target_type="user",
            target_id=str(target.id),
            payload={"email": target.email, "resource": f"{grant.resource_type}:{grant.resource_ref}", **changes},
        )
    await session.commit()
    return grant


async def delete_grant(session: AsyncSession, *, actor_user: User, grant_id: UUID) -> None:
    _, grant, target = await _load_grant_for_manage(session, actor_user, grant_id)
    resource = f"{grant.resource_type}:{grant.resource_ref}"
    await repository.remove_grant(session, grant)
    await repository.create_audit_log(
        session,
        actor_user_id=actor_user.id,
        event_type="admin.grant.delete",
        target_type="user",
        target_id=str(target.id),
        payload={"email": target.email, "resource": resource},
    )
    await session.commit()


async def load_manageable_user(session: AsyncSession, *, actor_user: User, user_id: UUID) -> User:
    """The target user, only if the actor outranks them (same rule as every other admin action)."""
    actor = await _actor_for(session, actor_user)
    target, target_role = await _load_target(session, user_id)
    ensure_can_manage(actor, Actor(is_superuser=target.is_superuser, role=target_role))
    return target
