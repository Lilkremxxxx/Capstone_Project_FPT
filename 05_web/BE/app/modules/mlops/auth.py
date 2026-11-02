"""Writers are the GPU machines (Bearer `fst_…` token, sha256 in app.api_tokens) or the owner signed in to the web."""

from __future__ import annotations

import hashlib
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.db.session import get_session
from app.modules.auth.permissions import bearer_scheme
from app.modules.auth.service import get_principal_from_access_token
from app.modules.mlops.models import ApiToken

PREFIX = "fst_"


@dataclass(slots=True)
class Writer:
    kind: str  # "token" | "owner"
    name: str
    user_id: UUID | None = None


def hash_token(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


def new_token() -> str:
    return PREFIX + secrets.token_urlsafe(32)


async def get_writer(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_session),
) -> Writer:
    if credentials is None:
        raise AppError(code="authentication_required", message="Authentication is required.", status_code=401)
    raw = credentials.credentials
    if raw.startswith(PREFIX):
        row = await session.scalar(select(ApiToken).where(ApiToken.token_hash == hash_token(raw)))
        if row is None or row.revoked_at is not None:
            raise AppError(code="invalid_token", message="Token không hợp lệ hoặc đã thu hồi.", status_code=401)
        row.last_used_at = datetime.now(UTC)
        await session.commit()
        return Writer(kind="token", name=row.name, user_id=row.created_by)
    principal = await get_principal_from_access_token(session, raw)
    if not principal.user.is_superuser:
        raise AppError(code="permission_denied", message="Chỉ chủ sở hữu hoặc token máy mới được ghi.", status_code=403)
    return Writer(kind="owner", name=principal.user.email, user_id=principal.user.id)
