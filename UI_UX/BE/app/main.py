from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.exception_handlers import register_exception_handlers
from app.api.router import api_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.core.middleware import RequestContextMiddleware, SecurityHeadersMiddleware
from app.spa import mount_spa


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    workers = get_settings().run_background_workers  # exactly one instance should own the background loops
    if workers:
        pass  # no background loops yet; the intraday/MLOps workers of later phases hook in here
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    if settings.app_env not in ("development", "test"):  # fail closed: weak config must not reach a public instance
        weak = (
            settings.secret_key == "change-me"
            or len(settings.secret_key) < 32
            or "change-me" in settings.database_url
            or not settings.cookie_secure
        )
        if weak:
            raise RuntimeError("Refusing to start: set a 32+ char SECRET_KEY, a real DATABASE_URL, COOKIE_SECURE=true.")
    configure_logging(settings)

    docs = settings.app_env != "production"  # the API schema is a map of the attack surface: not served in production
    app = FastAPI(
        title=settings.app_name,
        lifespan=lifespan,
        openapi_url=f"{settings.api_v1_prefix}/openapi.json" if docs else None,
        docs_url=f"{settings.api_v1_prefix}/docs" if docs else None,
        redoc_url=f"{settings.api_v1_prefix}/redoc" if docs else None,
    )

    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(SecurityHeadersMiddleware, hsts=settings.app_env == "production")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)
    app.include_router(api_router, prefix=settings.api_v1_prefix)
    if not settings.mlops_ingest:  # the Tailscale instance serves health and MLOps only, no UI
        mount_spa(app, settings.frontend_dist)  # last, so its catch-all never shadows an API route
    return app


app = create_app()
