from __future__ import annotations

from functools import lru_cache
from typing import Annotated, Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "FinSTAR Console"
    app_env: Literal["development", "staging", "production", "test"] = "development"
    api_v1_prefix: str = "/api/v1"
    web_origin: str = "http://localhost:5173"

    database_url: str = "postgresql+asyncpg://finstar_app:change-me@127.0.0.1:5432/finstar_app"

    secret_key: str = "change-me"
    access_token_ttl_minutes: int = 15
    refresh_token_ttl_days: int = 30
    cookie_name: str = "refresh_token"
    cookie_secure: bool = False
    cookie_domain: str | None = None
    cookie_samesite: Literal["lax", "strict", "none"] = "lax"

    cors_allowed_origins: Annotated[list[str], NoDecode] = Field(default_factory=lambda: ["http://localhost:5173"])

    # Read-only role on fin_cap (market data) for the DB explorer of Phase 3; never the superuser.
    reader_pg_host: str = "127.0.0.1"
    reader_pg_port: int = 5432
    reader_pg_user: str = "fin_read"
    reader_pg_password: str | None = None
    fincap_database_url: str | None = None

    # Phase 3 read-only views over the data pipeline on this machine (FPT_Capstone checkout).
    capstone_root: str = str(__import__("pathlib").Path(__file__).resolve().parents[4])

    # Relation graph JSON of the DB explorer (BE/scripts/export_kg.py). Unset = UI_UX/BE/data/kg next to this code.
    kg_dir: str | None = None

    # Serve the MLOps writer routes (machine pushes). Only the Tailscale unit sets it; the public instance must not.
    mlops_ingest: bool = False

    # vnstock calls per minute for the intraday worker: guest tier allows 20, a free registered key 60.
    intraday_rpm: int = 18

    # Owner and co-admins must turn on TOTP before using admin screens (off for v1, see PLAN §4.1).
    require_mfa_for_admins: bool = False
    mfa_issuer: str = "FinSTAR Console"

    # Google sign-in. Without a client id/secret the button just reports "not configured".
    google_client_id: str | None = None
    google_client_secret: str | None = None
    google_redirect_uri: str | None = None  # default: {web_origin}/api/v1/auth/google/callback

    # Telegram alerts go through the Bot API (sending never conflicts with another process polling the same bot).
    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None
    telegram_max_per_hour: int = 20
    notification_cooldown_seconds: int = 1800

    # Production serving (Phase 9). Unset = the API only, as in development (the Vite dev server serves the UI).
    frontend_dist: str | None = None
    # Only one backend instance should run background loops; the development instance sets this to false once the
    # production unit is live.
    run_background_workers: bool = True

    bootstrap_admin_email: str | None = None
    bootstrap_admin_password: str | None = None
    bootstrap_admin_name: str = "Owner"

    @field_validator("cors_allowed_origins", mode="before")
    @classmethod
    def split_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, list):
            return value
        return [item.strip() for item in value.split(",") if item.strip()]

    @property
    def refresh_cookie_max_age(self) -> int:
        return self.refresh_token_ttl_days * 24 * 60 * 60


@lru_cache
def get_settings() -> Settings:
    return Settings()
