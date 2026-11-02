"""Public (no login) legal documents: Google's OAuth consent screen and visitors need these without an account."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Response

from app.core.exceptions import AppError
from app.modules.legal.content import DOCS

router = APIRouter()


def _doc(name: str, response: Response) -> dict[str, Any]:
    if name not in DOCS:
        raise AppError(code="not_found", message="Không tìm thấy tài liệu.", status_code=404)
    response.headers["Cache-Control"] = "public, max-age=3600"
    return DOCS[name]


@router.get("/privacy")
async def privacy(response: Response) -> dict[str, Any]:
    return _doc("privacy", response)


@router.get("/terms")
async def terms(response: Response) -> dict[str, Any]:
    return _doc("terms", response)
