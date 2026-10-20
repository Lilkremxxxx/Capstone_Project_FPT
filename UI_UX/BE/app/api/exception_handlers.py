from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.exceptions import AppError


def _error_body(*, request: Request, code: str, message: str, details: Any, status_code: int) -> dict[str, Any]:
    return {
        "error": {
            "code": code,
            "message": message,
            "details": details,
            "request_id": getattr(request.state, "request_id", None),
        },
        "status_code": status_code,
    }


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_body(
                request=request,
                code=exc.code,
                message=exc.message,
                details=exc.details,
                status_code=exc.status_code,
            ),
        )

    @app.exception_handler(HTTPException)
    async def handle_http_error(request: Request, exc: HTTPException) -> JSONResponse:
        detail = exc.detail if isinstance(exc.detail, dict) else {"reason": exc.detail}
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_body(
                request=request,
                code="http_error",
                message="The request could not be completed.",
                details=detail,
                status_code=exc.status_code,
            ),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content=_error_body(
                request=request,
                code="validation_error",
                message="Request validation failed.",
                details=jsonable_encoder(exc.errors()),  # ctx may hold a ValueError from a field_validator
                status_code=422,
            ),
        )
