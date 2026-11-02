from __future__ import annotations

from collections.abc import Callable

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.db.session import get_session
from app.modules.auth.service import Principal, ensure_mfa_ok, get_principal_from_access_token

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_principal(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_session),
) -> Principal:
    if credentials is None:
        raise AppError(code="authentication_required", message="Authentication is required.", status_code=401)
    return await get_principal_from_access_token(session, credentials.credentials)


def require_permissions(*required_permissions: str) -> Callable:
    async def dependency(
        principal: Principal = Depends(get_current_principal), session: AsyncSession = Depends(get_session)
    ) -> Principal:
        await ensure_mfa_ok(session, principal.user)
        if principal.user.is_superuser:
            return principal

        missing = [permission for permission in required_permissions if permission not in principal.permissions]
        if missing:
            raise AppError(
                code="permission_denied",
                message="You do not have permission to perform this action.",
                status_code=403,
                details={"missing_permissions": missing},
            )
        return principal

    return dependency
