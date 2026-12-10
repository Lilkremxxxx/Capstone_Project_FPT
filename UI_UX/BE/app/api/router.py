from fastapi import APIRouter, Depends

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.modules.admin.router import router as admin_router
from app.modules.auth.passkeys import router as passkeys_router
from app.modules.auth.router import router as auth_router
from app.modules.benchmark.router import router as benchmark_router
from app.modules.data.router import kg_router
from app.modules.data.router import router as data_router
from app.modules.health.router import router as health_router
from app.modules.legal.router import router as legal_router
from app.modules.market.router import router as market_router
from app.modules.mlops.router import router as mlops_router
from app.modules.notifications.router import router as notifications_router
from app.modules.pipeline.router import router as pipeline_router
from app.modules.predictions.router import router as predictions_router
from app.modules.users.router import router as users_router


async def not_on_ingest_instance() -> None:
    """The Tailscale instance (MLOPS_INGEST) is a second process: passkey ceremony state lives in memory per process,
    so it must not serve passkeys at all."""
    if get_settings().mlops_ingest:
        raise AppError(code="not_found", message="Not found.", status_code=404)


api_router = APIRouter()
api_router.include_router(health_router, tags=["health"])
api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(
    passkeys_router, prefix="/auth/passkeys", tags=["auth"], dependencies=[Depends(not_on_ingest_instance)]
)
api_router.include_router(users_router, prefix="/users", tags=["users"])
api_router.include_router(legal_router, prefix="/legal", tags=["legal"])
api_router.include_router(market_router, prefix="/market", tags=["market"])
api_router.include_router(benchmark_router, prefix="/benchmark", tags=["benchmark"])
api_router.include_router(kg_router, prefix="/data", tags=["data"])
api_router.include_router(data_router, prefix="/data", tags=["data"])
api_router.include_router(mlops_router, prefix="/mlops", tags=["mlops"])
api_router.include_router(pipeline_router, prefix="/pipeline", tags=["pipeline"])
api_router.include_router(predictions_router, prefix="/predictions", tags=["predictions"])
api_router.include_router(admin_router, prefix="/admin", tags=["admin"])
api_router.include_router(notifications_router, prefix="/notifications", tags=["notifications"])
