from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.users.models import User


async def update_profile(session: AsyncSession, *, user_id: UUID, full_name: str) -> User | None:
    user = await session.scalar(select(User).where(User.id == user_id))
    if user is None:
        return None
    user.full_name = full_name.strip()
    await session.flush()
    return user


async def get_user(session: AsyncSession, *, user_id: UUID) -> User | None:
    return await session.scalar(select(User).where(User.id == user_id))
