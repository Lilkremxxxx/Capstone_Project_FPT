from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.modules.market.universe import SYMBOLS


def _clean_watchlist(value: list[str]) -> list[str]:
    out = [v.upper().strip() for v in value]
    bad = [v for v in out if v not in SYMBOLS]
    if bad:
        raise ValueError(f"Mã không thuộc 48 mã: {', '.join(bad)}")
    return list(dict.fromkeys(out))[:8]


class Preferences(BaseModel):
    """Per-user UI preferences. Bounds are enforced here so the DB never holds values the UI cannot render."""

    model_config = ConfigDict(extra="forbid")

    glass_alpha: float = Field(default=0.14, ge=0.04, le=0.6)
    glass_blur: int = Field(default=24, ge=8, le=40)
    theme: Literal["light", "dark", "system"] = "dark"  # the chosen design is dark-first (design/DESIGN.md)
    reduce_motion: bool = False
    reduce_transparency: bool = False
    animated_bg: bool = True
    watchlist: list[str] = Field(default_factory=lambda: ["GMD", "HAH"], max_length=8)

    _watchlist = field_validator("watchlist")(classmethod(lambda cls, v: _clean_watchlist(v)))


class PreferencesPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    glass_alpha: float | None = Field(default=None, ge=0.04, le=0.6)
    glass_blur: int | None = Field(default=None, ge=8, le=40)
    theme: Literal["light", "dark", "system"] | None = None
    reduce_motion: bool | None = None
    reduce_transparency: bool | None = None
    animated_bg: bool | None = None
    watchlist: list[str] | None = Field(default=None, max_length=8)

    _watchlist = field_validator("watchlist")(classmethod(lambda cls, v: None if v is None else _clean_watchlist(v)))


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    full_name: str
    account_status: str
    is_active: bool
    is_superuser: bool
    email_verified: bool
    totp_enabled: bool
    preferences: Preferences
    created_at: datetime
    updated_at: datetime


class UpdateProfileRequest(BaseModel):
    full_name: str = Field(min_length=1, max_length=120)
