"""Admit and execute the private Kernel's read-only SQL requests."""

import logging

import anyio
from pydantic import BaseModel, ConfigDict
from starlette.responses import JSONResponse
from starlette.routing import Route

from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    QueryExecutionError,
    WorkbenchUnavailableError,
)
from ...query_admission import is_one_tokenized_read_query

_LOG = logging.getLogger(__name__)


class _Read(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    instance_id: str
    sql: str


def admit_sql_read(connection, sql):
    if not isinstance(sql, str):
        raise ValueError("SQL must be a string")
    admit_select = getattr(connection, "admit_select", None)
    if admit_select is not None:
        admit_select(sql)
        return
    try:
        statements = connection.extract_statements(sql)
    except Exception:
        if is_one_tokenized_read_query(sql):
            return
        raise ValueError(
            "public SQL must contain one native read query"
        ) from None
    if len(statements) != 1 or statements[0].type.name != "SELECT":
        raise ValueError(
            "public SQL must contain exactly one native SELECT statement"
        )


def _select(database, sql):
    with database() as connection:
        admit_sql_read(connection, sql)
        connection.execute("BEGIN TRANSACTION READ ONLY")
        try:
            return connection.execute(sql).fetchall()
        finally:
            connection.execute("ROLLBACK")


def sql_read_route(database, instance_id):
    async def database_read(request):
        try:
            try:
                query = _Read.model_validate(await request.json())
            except ValueError as error:
                raise ValueError("Invalid lifecycle SQL binding") from error
            if query.instance_id != instance_id:
                raise ValueError("Invalid lifecycle SQL binding")
            rows = await anyio.to_thread.run_sync(_select, database, query.sql)
            return JSONResponse({"result": {"rows": rows}})
        except (ValueError, QueryExecutionError) as error:
            code, message = "query_error", str(error)
        except RuntimeError, WorkbenchUnavailableError:
            code, message = (
                "workbench_unavailable",
                "Lifecycle SQL unavailable",
            )
        except Exception:
            _LOG.exception("Kernel lifecycle SQL failed")
            code, message = "query_error", "Lifecycle SQL failed"
        return JSONResponse({"error": {"code": code, "message": message}})

    return Route("/database/read", database_read, methods=["POST"])
