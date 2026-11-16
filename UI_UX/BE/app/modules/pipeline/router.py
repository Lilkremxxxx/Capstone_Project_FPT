from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncSession

from app.db.fincap import get_fincap
from app.db.session import get_session
from app.modules.auth.permissions import require_permissions
from app.modules.pipeline import service

router = APIRouter(dependencies=[Depends(require_permissions("ops:read"))])


@router.get("/status")
async def status(
    session: AsyncSession = Depends(get_session), fincap: AsyncConnection = Depends(get_fincap)
) -> dict[str, Any]:
    return await service.status(fincap, session)
