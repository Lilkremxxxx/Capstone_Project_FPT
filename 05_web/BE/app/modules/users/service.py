from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.modules.users import repository
from app.modules.users.models import User
from app.modules.users.schemas import Preferences, PreferencesPatch


async def update_current_user_profile(session: AsyncSession, *, user_id: UUID, full_name: str) -> User:
    user = await repository.update_profile(session, user_id=user_id, full_name=full_name)
    if user is None:
        raise AppError(code="user_not_found", message="User was not found.", status_code=404)
    await session.commit()
    return user


def merge_preferences(current: dict[str, object], patch: PreferencesPatch) -> Preferences:
    return Preferences.model_validate({**current, **patch.model_dump(exclude_none=True)})


async def update_current_user_preferences(
    session: AsyncSession, *, user_id: UUID, patch: PreferencesPatch
) -> Preferences:
    user = await repository.get_user(session, user_id=user_id)
    if user is None:
        raise AppError(code="user_not_found", message="User was not found.", status_code=404)
    merged = merge_preferences(user.preferences or {}, patch)
    user.preferences = merged.model_dump()  # new dict so SQLAlchemy sees the JSONB change
    await session.commit()
    return merged
