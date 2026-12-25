"""C221 execution for the complete inline Studio query tool."""

from uuid import uuid4

from .inline_result import InlineResultUnavailable, inline_result

QUERY_RUN = "query_run"


class QueryFailure(RuntimeError):
    """C221 failure without SQL text, partial rows, or inferred settlement."""

    def __init__(self, exchange, kind):
        self.exchange, self.kind = exchange, kind
        super().__init__(kind)


def query_tool():
    return {
        "name": QUERY_RUN,
        "description": "Run one read-only SQL statement against the selected Project. Return the complete matrix inline or a relative path to its CSV.",
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["sql"],
            "properties": {
                "sql": {"type": "string", "minLength": 1},
                "result_format": {"const": "json_matrix"},
            },
        },
    }


def sql_arguments(arguments):
    if not isinstance(arguments, dict) or arguments.keys() - {
        "sql",
        "result_format",
    }:
        raise ValueError("Expected query arguments")
    sql = arguments.get("sql")
    if not isinstance(sql, str) or not sql.strip() or "\x00" in sql:
        raise ValueError("Expected nonempty SQL")
    if arguments.get("result_format", "json_matrix") != "json_matrix":
        raise ValueError("Only the json_matrix result format is supported")
    return sql


def query_run(read, exchange, arguments):
    """Execute once through the caller's already verified, Project-scoped C209 read port.

    The port owns SQL admission and reply verification. This function cannot
    open a database, issue a grant, or retain or retrieve a Result.
    """
    sql = sql_arguments(arguments)
    outcome = read(exchange, sql)
    failure = getattr(outcome, "failure", None)
    if failure is not None:
        if failure not in {"sql", "io", "outcome_unknown"}:
            failure = "outcome_unknown"
        raise QueryFailure(exchange, failure)
    try:
        data = outcome.data
    except AttributeError:
        raise QueryFailure(exchange, "outcome_unknown") from None
    try:
        return inline_result(exchange, data)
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
