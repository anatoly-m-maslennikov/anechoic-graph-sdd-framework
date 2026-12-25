"""C221 execution for the bounded inline Studio query tool."""

from uuid import uuid4

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209 import (
    DatabaseCallError,
    DatabaseNotDispatched,
    DatabaseUnavailable,
)

from .inline_result import InlineResultUnavailable, inline_result

QUERY_RUN = "query_run"


class QueryFailure(RuntimeError):
    """C221 failure without SQL text, partial rows, or inferred settlement."""

    def __init__(self, exchange, kind):
        self.exchange, self.kind = exchange, kind
        super().__init__(kind)


def failure_kind(error, exchange):
    if error.invocation_id != exchange:
        return "outcome_unknown"
    if error.code == "invalid_input":
        return "sql"
    if error.code == "read_failed":
        index = error.reply["error"].get("statement_index")
        return (
            "sql" if type(index) is int and index == 0 else "outcome_unknown"
        )
    if error.code in ("database_unavailable", "database_grant_denied"):
        return "io"
    return "outcome_unknown"


def query_tool():
    return {
        "name": QUERY_RUN,
        "description": "Run one read-only SQL statement against the selected Project and return a complete inline matrix.",
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["sql"],
            "properties": {
                "sql": {"type": "string", "minLength": 1},
                "result_format": {"const": "json_matrix"},
                "result_delivery": {"const": "inline"},
            },
        },
    }


def sql_arguments(arguments):
    if not isinstance(arguments, dict) or arguments.keys() - {
        "sql",
        "result_format",
        "result_delivery",
    }:
        raise ValueError("Expected inline query arguments")
    sql = arguments.get("sql")
    if not isinstance(sql, str) or not sql.strip() or "\x00" in sql:
        raise ValueError("Expected nonempty SQL")
    if (
        arguments.get("result_format", "json_matrix") != "json_matrix"
        or arguments.get("result_delivery", "inline") != "inline"
    ):
        raise ValueError("Only inline json_matrix delivery is supported")
    return sql


def query_run(read, exchange, arguments):
    """Execute once through the caller's already verified, Project-scoped C209 read port.

    The port owns SQL admission and reply verification. This function cannot
    open a database, issue a grant, or retain or retrieve a Result.
    """
    sql = sql_arguments(arguments)
    try:
        reply = read(exchange, sql)
    except DatabaseCallError as error:
        raise QueryFailure(exchange, failure_kind(error, exchange)) from None
    except DatabaseNotDispatched:
        raise QueryFailure(exchange, "io") from None
    except DatabaseUnavailable:
        raise QueryFailure(exchange, "outcome_unknown") from None
    if (
        not isinstance(reply, dict)
        or reply.get("invocation_id") != exchange
        or "data" not in reply
    ):
        raise QueryFailure(exchange, "outcome_unknown")
    try:
        return inline_result(exchange, reply["data"])
    except InlineResultUnavailable:
        raise QueryFailure(exchange, "delivery") from None


class QueryPort:
    """Private C206 relay port for a reader already bound by the Runtime."""

    def __init__(self, owner, read):
        self.owner = owner
        self._read = read

    def catalog(self):
        return query_tool()

    def invoke(self, exchange, arguments):
        with self.owner._lifecycle:
            if self.owner.readiness is None:
                return 503, self._error(exchange, "route_unavailable")
            try:
                result = query_run(self._read, exchange, arguments)
            except QueryFailure as failure:
                status = {
                    "sql": 422,
                    "delivery": 422,
                    "io": 503,
                    "outcome_unknown": 502,
                }[failure.kind]
                return status, self._error(failure.exchange, failure.kind)
            return 200, {"exchange_id": exchange, "result": result}

    @staticmethod
    def _error(exchange, kind):
        return {
            "error": kind,
            "exchange_id": exchange,
            "trace_id": uuid4().hex,
        }
