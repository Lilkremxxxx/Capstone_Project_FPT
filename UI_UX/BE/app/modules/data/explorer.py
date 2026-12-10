"""Read-only Postgres browser over exactly two databases (port of Linux-Dashboard `system/databases.py`).

`fin_cap` is read as `fin_read`; `finstar_app` with the app's own credentials in a read-only transaction. Both get an
8 s statement timeout. Schema/table names are looked up in the catalog before being quoted into SQL. Sensitive columns
are masked (password-like for everyone, token-like for non-owners), long cells are cut, vectors summarised.
"""

from __future__ import annotations

import asyncio
import re
from typing import Any

import asyncpg
from sqlalchemy.engine import make_url

from app.core.config import get_settings
from app.core.exceptions import AppError

DATABASES = ("fin_cap", "finstar_app")  # allowlist: the server hosts other databases that must never be listed
HIDDEN_SCHEMAS = ("pg_catalog", "information_schema", "pg_toast")
OWNER_ONLY_SCHEMAS = {
    ("finstar_app", "app"),  # users, sessions, tokens
    ("fin_cap", "finstar_gt"),  # ground truth and train tables: labels of every split, test included
}
OWNER_ONLY_TABLES = {
    ("finstar_app", "mlops", "predictions"),  # test scores
    ("finstar_app", "mlops", "run_metrics"),
    ("fin_cap", "bctc", "train_ready_v5"),  # labels of every split
    ("fin_cap", "finstar", "labels"),
}


def owner_only(database: str, schema: str, table: str) -> bool:
    return (database, schema) in OWNER_ONLY_SCHEMAS or (database, schema, table) in OWNER_ONLY_TABLES


ALWAYS_MASKED = re.compile(r"pass|hash|salt|secret|private", re.IGNORECASE)
OWNER_ONLY = re.compile(r"token|key|otp|cookie|credential|session", re.IGNORECASE)
MAX_LIMIT = 100
MAX_OFFSET = 100_000
MAX_CELL = 500
CONSOLE_ROWS = 500
MASK = "••••••"
_BINARY_TYPES = {"bytea"}
_VECTOR_TYPES = {"vector", "halfvec", "sparsevec"}
_SELECT_RE = re.compile(r"^\s*(select|with)\b", re.IGNORECASE)

_gate = asyncio.Semaphore(2)


def valid_db(name: str) -> str:
    if name not in DATABASES:
        raise AppError(
            code="database_not_found", message="Database không nằm trong danh sách cho phép.", status_code=404
        )
    return name


def quote_ident(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def is_sensitive(column: str, *, is_owner: bool = False) -> bool:
    return bool(ALWAYS_MASKED.search(column)) or (not is_owner and bool(OWNER_ONLY.search(column)))


def cell_expression(column: str, type_name: str, masked: bool) -> str:
    if masked:
        return f"CASE WHEN {column} IS NULL THEN NULL ELSE '{MASK}' END"
    if type_name in _BINARY_TYPES:
        return f"CASE WHEN {column} IS NULL THEN NULL ELSE '<' || octet_length({column}) || ' bytes>' END"
    if type_name in _VECTOR_TYPES:
        return f"CASE WHEN {column} IS NULL THEN NULL ELSE '<vector>' END"
    return f"left({column}::text, {MAX_CELL + 1})"


def finish_cell(value: str | None) -> str | None:
    if value is not None and len(value) > MAX_CELL:
        return value[:MAX_CELL] + "…"
    return value


def console_sql(sql: str) -> str:
    """UX guard only: the real boundary is the read-only transaction + role privileges + statement timeout."""
    body = sql.strip().rstrip(";").strip()
    if not body or not _SELECT_RE.match(body):
        raise AppError(code="select_only", message="Console chỉ chạy SELECT/WITH.", status_code=422)
    if ";" in body:
        raise AppError(code="select_only", message="Chỉ một câu lệnh mỗi lần.", status_code=422)
    return f"SELECT * FROM ({body}) q LIMIT {CONSOLE_ROWS}"


def _params(database: str) -> dict[str, Any]:
    s = get_settings()
    if database == "fin_cap":
        if not s.reader_pg_password:
            raise AppError(code="db_not_configured", message="Trình duyệt DB chưa cấu hình.", status_code=503)
        return {
            "host": s.reader_pg_host,
            "port": s.reader_pg_port,
            "user": s.reader_pg_user,
            "password": s.reader_pg_password,
        }
    u = make_url(s.database_url)
    return {"host": u.host, "port": u.port or 5432, "user": u.username, "password": u.password}


async def _connect(database: str) -> asyncpg.Connection:
    try:
        return await asyncpg.connect(
            **_params(database),
            database=database,
            timeout=5,
            command_timeout=8,
            server_settings={
                "application_name": "finstar-console-browser",
                "default_transaction_read_only": "on",
                "statement_timeout": "8000",
            },
        )
    except asyncpg.InvalidCatalogNameError as exc:
        raise AppError(code="database_not_found", message="Không tìm thấy database.", status_code=404) from exc
    except asyncpg.InsufficientPrivilegeError as exc:
        raise AppError(code="database_forbidden", message="Không có quyền vào database này.", status_code=403) from exc
    except (OSError, asyncpg.PostgresError, TimeoutError) as exc:
        raise AppError(code="db_unavailable", message="Không kết nối được máy chủ DB.", status_code=503) from exc


async def list_databases() -> list[dict[str, Any]]:
    async with _gate:
        conn = await _connect("fin_cap")
        try:
            rows = await conn.fetch(
                "SELECT datname AS name, pg_database_size(datname) AS size FROM pg_database "
                "WHERE datname = ANY($1::text[]) ORDER BY datname",
                list(DATABASES),
            )
        finally:
            await conn.close()
    return [dict(r) | {"connectable": True} for r in rows]


async def list_tables(database: str, *, is_owner: bool) -> list[dict[str, Any]]:
    valid_db(database)
    async with _gate:
        conn = await _connect(database)
        try:
            rows = await conn.fetch(
                """
                SELECT n.nspname AS schema, c.relname AS name,
                       CASE c.relkind WHEN 'r' THEN 'table' WHEN 'p' THEN 'table'
                            WHEN 'v' THEN 'view' ELSE 'matview' END AS kind,
                       CASE WHEN c.reltuples >= 0 THEN c.reltuples::bigint END AS estimated_rows,
                       CASE WHEN c.relkind IN ('r','p','m') THEN pg_total_relation_size(c.oid) END AS size
                FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
                WHERE c.relkind IN ('r','p','v','m') AND n.nspname <> ALL($1::text[])
                  AND n.nspname NOT LIKE 'pg\\_temp%'
                ORDER BY n.nspname, c.relname
                """,
                list(HIDDEN_SCHEMAS),
            )
        finally:
            await conn.close()
    return [dict(r) for r in rows if is_owner or not owner_only(database, r["schema"], r["name"])]


async def table_rows(database: str, schema: str, table: str, limit: int, offset: int, *, is_owner: bool) -> dict:
    valid_db(database)
    # System catalogs are closed to everyone, the owner too: pg_stats samples real values (password hashes) of any
    # column the connected role can read, and none of its column names trip the masks below.
    hidden = schema in HIDDEN_SCHEMAS or schema.startswith("pg_")
    if hidden or (not is_owner and owner_only(database, schema, table)):
        raise AppError(code="table_not_found", message="Không tìm thấy bảng.", status_code=404)
    limit = max(1, min(limit, MAX_LIMIT))
    offset = max(0, min(offset, MAX_OFFSET))
    async with _gate:
        conn = await _connect(database)
        try:
            columns = await conn.fetch(
                """
                SELECT a.attname AS name, format_type(a.atttypid, a.atttypmod) AS type, t.typname AS type_name
                FROM pg_attribute a
                JOIN pg_class c ON c.oid = a.attrelid JOIN pg_namespace n ON n.oid = c.relnamespace
                JOIN pg_type t ON t.oid = a.atttypid
                WHERE n.nspname = $1 AND c.relname = $2 AND c.relkind IN ('r','p','v','m')
                  AND a.attnum > 0 AND NOT a.attisdropped ORDER BY a.attnum
                """,
                schema,
                table,
            )
            if not columns:
                raise AppError(code="table_not_found", message="Không tìm thấy bảng.", status_code=404)
            estimate = await conn.fetchval(
                "SELECT CASE WHEN c.reltuples >= 0 THEN c.reltuples::bigint END FROM pg_class c "
                "JOIN pg_namespace n ON n.oid = c.relnamespace WHERE n.nspname = $1 AND c.relname = $2",
                schema,
                table,
            )
            masked = [is_sensitive(c["name"], is_owner=is_owner) for c in columns]
            select_list = ", ".join(
                f"{cell_expression(quote_ident(c['name']), c['type_name'], m)} AS c{i}"
                for i, (c, m) in enumerate(zip(columns, masked, strict=True))
            )
            sql = f"SELECT {select_list} FROM {quote_ident(schema)}.{quote_ident(table)} LIMIT $1 OFFSET $2"  # noqa: S608
            records = await conn.fetch(sql, limit, offset)
        finally:
            await conn.close()
    return {
        "database": database,
        "schema": schema,
        "table": table,
        "columns": [{"name": c["name"], "type": c["type"], "masked": m} for c, m in zip(columns, masked, strict=True)],
        "rows": [[finish_cell(r[f"c{i}"]) for i in range(len(columns))] for r in records],
        "limit": limit,
        "offset": offset,
        "estimated_total": estimate,
    }


async def run_console(database: str, sql: str) -> dict[str, Any]:
    """Owner-only SELECT console: read-only transaction, 8 s timeout, 500 rows, cells cut like the browser."""
    valid_db(database)
    wrapped = console_sql(sql)
    async with _gate:
        conn = await _connect(database)
        try:
            try:
                records = await conn.fetch(wrapped)
            except asyncpg.QueryCanceledError as exc:
                raise AppError(code="query_timeout", message="Câu lệnh quá 8 giây, đã huỷ.", status_code=408) from exc
            except (asyncpg.PostgresError, asyncpg.PostgresSyntaxError) as exc:
                raise AppError(code="query_error", message=str(exc).split("\n")[0][:300], status_code=422) from exc
        finally:
            await conn.close()
    columns = list(records[0].keys()) if records else []
    return {
        "database": database,
        "columns": columns,
        "rows": [[finish_cell(None if v is None else str(v)) for v in r.values()] for r in records],
        "truncated": len(records) >= CONSOLE_ROWS,
    }
