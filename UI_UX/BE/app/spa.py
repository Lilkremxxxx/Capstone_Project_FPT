"""Serves the built React app from the backend, so one process on one origin handles the UI and /api.

Hashed files under /assets are cached for a year; index.html is never cached, so a new build is picked up on the next
visit. Any other path that is not /api falls back to index.html (client-side routing). Unknown /api paths stay
JSON 404s.
"""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles

from app.core.exceptions import AppError

IMMUTABLE = "public, max-age=31536000, immutable"


class ImmutableAssets(StaticFiles):
    async def get_response(self, path: str, scope) -> Response:
        response = await super().get_response(path, scope)
        if response.status_code == 200:
            response.headers["Cache-Control"] = IMMUTABLE
        return response


def mount_spa(app: FastAPI, dist: str | None) -> bool:
    """Attach the UI if `dist` holds a build. Returns whether it did (False in development)."""
    root = Path(dist).resolve() if dist else None
    if root is None or not (root / "index.html").is_file():
        return False
    if (root / "assets").is_dir():
        app.mount("/assets", ImmutableAssets(directory=root / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    async def spa(path: str) -> FileResponse:
        if path == "api" or path.startswith("api/"):
            raise AppError(code="not_found", message="Not found.", status_code=404)
        candidate = (root / path).resolve()
        inside = os.path.commonpath([root, candidate]) == str(root)  # never serve anything outside the build
        if path and inside and candidate.is_file():
            return FileResponse(candidate, headers={"Cache-Control": "public, max-age=86400"})
        return FileResponse(root / "index.html", headers={"Cache-Control": "no-cache"})

    return True
