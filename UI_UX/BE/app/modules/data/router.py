from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query, Request, Response
from fastapi import Path as PathParam
from pydantic import BaseModel, Field

from app.core.exceptions import AppError
from app.modules.auth.permissions import get_current_principal, require_permissions
from app.modules.data import explorer, kg

router = APIRouter(dependencies=[Depends(require_permissions("ops:read"))])


class ConsoleRequest(BaseModel):
    database: str
    sql: str = Field(min_length=1, max_length=20_000)


@router.get("/databases")
async def databases() -> list[dict[str, Any]]:
    return await explorer.list_databases()


@router.get("/databases/{database}/tables")
async def tables(database: str, principal=Depends(get_current_principal)) -> list[dict[str, Any]]:
    return await explorer.list_tables(database, is_owner=principal.user.is_superuser)


@router.get("/databases/{database}/tables/{schema}/{table}")
async def rows(
    database: str,
    schema: str,
    table: str,
    limit: int = Query(default=50, ge=1, le=explorer.MAX_LIMIT),
    offset: int = Query(default=0, ge=0, le=explorer.MAX_OFFSET),
    principal=Depends(get_current_principal),
) -> dict[str, Any]:
    return await explorer.table_rows(database, schema, table, limit, offset, is_owner=principal.user.is_superuser)


@router.post("/console")
async def console(payload: ConsoleRequest, principal=Depends(get_current_principal)) -> dict[str, Any]:
    if not principal.user.is_superuser:
        raise AppError(code="forbidden", message="Console SQL chỉ dành cho chủ sở hữu.", status_code=403)
    return await explorer.run_console(payload.database, payload.sql)


# Relation graph page (/app/graph): open to every signed-in user (graph:read, migration 0005), unlike the DB explorer.
# Plain def: the first read of a changed file runs in the threadpool.
kg_router = APIRouter(dependencies=[Depends(require_permissions("graph:read"))])


@kg_router.get("/kg/graph")
def kg_graph(request: Request) -> Response:
    return kg.graph(request)


@kg_router.get("/kg/edges/{edge_id}/evidence")
def kg_evidence(request: Request, edge_id: str = PathParam(pattern=r"^[0-9a-f]{12}$")) -> Response:
    return kg.evidence(request, edge_id)
