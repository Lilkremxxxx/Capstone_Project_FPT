from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.modules.auth.permissions import get_current_principal
from app.modules.users.schemas import Preferences, PreferencesPatch, UpdateProfileRequest, UserOut
from app.modules.users.service import update_current_user_preferences, update_current_user_profile

router = APIRouter()


@router.get("/me", response_model=UserOut)
async def get_my_profile(principal=Depends(get_current_principal)) -> UserOut:
    return UserOut.model_validate(principal.user)


@router.patch("/me", response_model=UserOut)
async def update_my_profile(
    payload: UpdateProfileRequest,
    principal=Depends(get_current_principal),
    session: AsyncSession = Depends(get_session),
) -> UserOut:
    user = await update_current_user_profile(
        session,
        user_id=principal.user.id,
        full_name=payload.full_name,
    )
    return UserOut.model_validate(user)


@router.get("/me/preferences", response_model=Preferences)
async def get_my_preferences(principal=Depends(get_current_principal)) -> Preferences:
    return Preferences.model_validate(principal.user.preferences or {})


@router.patch("/me/preferences", response_model=Preferences)
async def update_my_preferences(
    payload: PreferencesPatch,
    principal=Depends(get_current_principal),
    session: AsyncSession = Depends(get_session),
) -> Preferences:
    return await update_current_user_preferences(session, user_id=principal.user.id, patch=payload)
