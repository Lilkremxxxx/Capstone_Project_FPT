from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.modules.admin import service
from app.modules.admin.schemas import (
    AdminStatsOut,
    AdminUserOut,
    AuditLogOut,
    GrantCreate,
    GrantOut,
    GrantPatch,
    UserPatch,
)
from app.modules.auth import mfa_service
from app.modules.auth.permissions import require_permissions

router = APIRouter()


@router.get("/stats", response_model=AdminStatsOut)
async def stats(
    principal=Depends(require_permissions("admin:read")),
    session: AsyncSession = Depends(get_session),
) -> AdminStatsOut:
    _ = principal
    return AdminStatsOut(**await service.get_admin_stats(session))


@router.get("/audit-logs", response_model=list[AuditLogOut])
async def audit_logs(
    limit: int = Query(default=20, ge=1, le=100),
    principal=Depends(require_permissions("admin:read")),
    session: AsyncSession = Depends(get_session),
) -> list[AuditLogOut]:
    _ = principal
    rows = await service.get_recent_audit_logs(session, limit=limit)
    return [AuditLogOut.model_validate(row) for row in rows]


@router.get("/users", response_model=list[AdminUserOut])
async def users(
    account_status: str | None = Query(default=None, pattern="^(pending|active|disabled)$"),
    principal=Depends(require_permissions("admin:users")),
    session: AsyncSession = Depends(get_session),
) -> list[AdminUserOut]:
    _ = principal
    return await service.list_users(session, status=account_status)


@router.patch("/users/{user_id}", response_model=AdminUserOut)
async def patch_user(
    user_id: UUID,
    payload: UserPatch,
    principal=Depends(require_permissions("admin:users")),
    session: AsyncSession = Depends(get_session),
) -> AdminUserOut:
    out = await service.update_user(session, actor_user=principal.user, user_id=user_id, patch=payload)
    return out


@router.get("/users/{user_id}/grants", response_model=list[GrantOut])
async def user_grants(
    user_id: UUID,
    principal=Depends(require_permissions("admin:users")),
    session: AsyncSession = Depends(get_session),
) -> list[GrantOut]:
    grants = await service.list_user_grants(session, actor_user=principal.user, user_id=user_id)
    return [GrantOut.model_validate(g) for g in grants]


@router.post("/users/{user_id}/grants", response_model=GrantOut, status_code=status.HTTP_201_CREATED)
async def add_grant(
    user_id: UUID,
    payload: GrantCreate,
    principal=Depends(require_permissions("admin:users")),
    session: AsyncSession = Depends(get_session),
) -> GrantOut:
    grant = await service.create_grant(session, actor_user=principal.user, user_id=user_id, payload=payload)
    out = GrantOut.model_validate(grant)
    return out


@router.patch("/grants/{grant_id}", response_model=GrantOut)
async def patch_grant(
    grant_id: UUID,
    payload: GrantPatch,
    principal=Depends(require_permissions("admin:users")),
    session: AsyncSession = Depends(get_session),
) -> GrantOut:
    grant = await service.update_grant(session, actor_user=principal.user, grant_id=grant_id, patch=payload)
    out = GrantOut.model_validate(grant)
    return out


@router.delete("/grants/{grant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_grant(
    grant_id: UUID,
    principal=Depends(require_permissions("admin:users")),
    session: AsyncSession = Depends(get_session),
) -> Response:
    await service.delete_grant(session, actor_user=principal.user, grant_id=grant_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/users/{user_id}/mfa/reset", status_code=status.HTTP_204_NO_CONTENT)
async def reset_user_mfa(
    user_id: UUID,
    principal=Depends(require_permissions("admin:users")),
    session: AsyncSession = Depends(get_session),
) -> Response:
    target = await service.load_manageable_user(session, actor_user=principal.user, user_id=user_id)
    await mfa_service.admin_reset(session, actor=principal.user, target=target)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
