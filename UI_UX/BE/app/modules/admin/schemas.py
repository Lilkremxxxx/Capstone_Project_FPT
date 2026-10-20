from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AdminStatsOut(BaseModel):
    total_users: int
    pending_users: int
    active_refresh_sessions: int


class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    actor_user_id: UUID | None
    event_type: str
    target_type: str
    target_id: str | None
    payload: dict[str, object]
    created_at: datetime


class AdminUserOut(BaseModel):
    id: UUID
    email: str
    full_name: str
    account_status: str
    role: str
    is_superuser: bool
    totp_enabled: bool
    email_verified: bool
    created_at: datetime


class UserPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    account_status: Literal["active", "disabled"] | None = None
    role: Literal["normal", "teammate", "co_admin"] | None = None


ResourceType = Literal["folder", "database", "schema", "container", "unit", "script", "ssh", "agent"]
AccessLevel = Literal["read", "write", "operate"]


class GrantCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    resource_type: ResourceType
    resource_ref: str = Field(min_length=1, max_length=500)
    access: AccessLevel
    allow_destructive: bool = False
    expires_at: datetime | None = None


class GrantPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    access: AccessLevel | None = None
    allow_destructive: bool | None = None
    expires_at: datetime | None = None
    clear_expiry: bool = False


class GrantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    resource_type: str
    resource_ref: str
    access: str
    allow_destructive: bool
    expires_at: datetime | None
    created_at: datetime
