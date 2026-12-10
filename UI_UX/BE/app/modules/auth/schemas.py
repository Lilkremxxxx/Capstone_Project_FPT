from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, EmailStr, Field

from app.modules.users.schemas import UserOut


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    full_name: str = Field(min_length=1, max_length=120)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)  # length rules apply when choosing a password, not here


class RegisterResponse(BaseModel):
    status: str = "active"
    message: str = "Account created. You can sign in now."


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=12, max_length=128)


class CurrentUserResponse(BaseModel):
    user: UserOut
    permissions: list[str]
    mfa_setup_required: bool = False


class MfaChallengeResponse(BaseModel):
    mfa_required: bool = True
    mfa_token: str
    methods: list[str] = Field(default_factory=lambda: ["totp"])  # second-step options, preferred first


class MfaLoginRequest(BaseModel):
    mfa_token: str = Field(min_length=10, max_length=2048)
    code: str | None = Field(default=None, max_length=12)
    recovery_code: str | None = Field(default=None, max_length=32)
    passkey: dict[str, Any] | None = None  # {"state", "credential"} from /auth/passkeys/mfa/options


class MfaStatusResponse(BaseModel):
    enabled: bool
    enabled_at: datetime | None
    recovery_codes_left: int
    setup_required: bool


class MfaSetupResponse(BaseModel):
    secret: str
    otpauth_uri: str
    qr_svg: str


class MfaCodeRequest(BaseModel):
    code: str = Field(min_length=6, max_length=12)


class ReauthIn(BaseModel):
    """Proof for actions that plant a lasting way in: the password, or a passkey assertion {state, credential}."""

    password: str | None = Field(default=None, max_length=128)
    passkey: dict[str, Any] | None = None


class MfaEnableRequest(MfaCodeRequest, ReauthIn):
    pass


class MfaDisableRequest(BaseModel):
    password: str = Field(min_length=1, max_length=128)
    code: str | None = Field(default=None, max_length=12)
    recovery_code: str | None = Field(default=None, max_length=32)


class RecoveryCodesResponse(BaseModel):
    recovery_codes: list[str]


class AuthResponse(CurrentUserResponse):
    access_token: str
    token_type: str = "bearer"
