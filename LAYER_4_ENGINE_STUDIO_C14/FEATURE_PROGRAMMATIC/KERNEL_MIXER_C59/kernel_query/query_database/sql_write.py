"""Execute a Project-bound SQL batch as one database transaction."""

import logging
from secrets import compare_digest

import anyio
from pydantic import BaseModel, ConfigDict, Field, JsonValue
from starlette.responses import JSONResponse
from starlette.routing import Route

_LOG = logging.getLogger(__name__)
_MAX_REQUEST_BYTES = 16 * 1024 * 1024
_WRITE_TYPES = {
    "ALTER",
    "CREATE",
    "DELETE",
    "DROP",
    "INSERT",
    "MERGE_INTO",
    "UPDATE",
}


class _Statement(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    sql: str = Field(min_length=1)
    parameters: list[JsonValue]


class _Batch(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    instance_id: str
    statements: list[_Statement] = Field(min_length=1, max_length=256)


async def _read_batch(request):
    data = bytearray()
    async for chunk in request.stream():
        if len(data) + len(chunk) > _MAX_REQUEST_BYTES:
            raise ValueError("SQL batch exceeds the request limit")
        data.extend(chunk)
    return _Batch.model_validate_json(data)


def _write_batch(database, statements):
    with database() as connection:
        write = getattr(connection, "execute_producer_write", None)
        if write is None:
            write = connection.execute
            for statement in statements:
                parsed = connection.extract_statements(statement.sql)
                if len(parsed) != 1 or parsed[0].type.name not in _WRITE_TYPES:
                    raise ValueError("Each batch entry must be one SQL write")
        connection.execute("BEGIN TRANSACTION")
        try:
            for statement in statements:
                write(statement.sql, statement.parameters)
            connection.execute("COMMIT")
        except BaseException:
            connection.execute("ROLLBACK")
            raise
    return len(statements)


def _error(code, message, status_code):
    return JSONResponse(
        {"error": {"code": code, "message": message}},
        status_code=status_code,
    )


def sql_write_route(database, instance_id, write_grant):
    async def database_write(request):
        headers = request.headers.getlist("authorization")
        if (
            not write_grant
            or len(headers) != 1
            or not compare_digest(
                headers[0].encode(), f"Bearer {write_grant}".encode()
            )
        ):
            return _error("write_denied", "SQL write grant denied", 403)
        try:
            batch = await _read_batch(request)
            if batch.instance_id != instance_id:
                return _error(
                    "write_denied", "SQL Project binding denied", 403
                )
            with anyio.CancelScope(shield=True):
                executed = await anyio.to_thread.run_sync(
                    _write_batch, database, batch.statements
                )
            return JSONResponse({"result": {"executed": executed}})
        except ValueError:
            return _error("value_error", "Invalid SQL batch", 400)
        except Exception:
            _LOG.exception("Kernel SQL batch failed")
            return _error("query_error", "SQL batch failed", 400)

    return Route("/database/write", database_write, methods=["POST"])
