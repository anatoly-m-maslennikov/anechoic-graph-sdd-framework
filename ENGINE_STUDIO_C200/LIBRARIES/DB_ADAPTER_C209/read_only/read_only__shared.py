"""Bound C209 read-only query adapter for a selected Project."""

from dataclasses import dataclass

from ..db_adapter__shared import (
    DatabaseCallError,
    DatabaseNotDispatched,
    DatabaseUnavailable,
)


@dataclass(frozen=True)
class ReadOutcome:
    """The only C209 read result exposed to the C221 query service."""

    data: object | None = None
    failure: str | None = None


class BoundReadAdapter:
    """Retain one Runtime-opened RO handle and its issued read context."""

    def __init__(self, adapter, handle, context):
        self._adapter = adapter
        self._handle = handle
        self._context = context

    def read(self, exchange, sql):
        try:
            reply = self._adapter.read_sql(
                self._handle, exchange, sql, context=self._context
            )
        except DatabaseCallError as error:
            return ReadOutcome(failure=_failure_kind(error, exchange))
        except DatabaseNotDispatched:
            return ReadOutcome(failure="io")
        except DatabaseUnavailable:
            return ReadOutcome(failure="outcome_unknown")
        if (
            not isinstance(reply, dict)
            or reply.get("invocation_id") != exchange
            or "data" not in reply
        ):
            return ReadOutcome(failure="outcome_unknown")
        return ReadOutcome(data=reply["data"])


def _failure_kind(error, exchange):
    if error.invocation_id != exchange:
        return "outcome_unknown"
    if error.code == "invalid_input":
        return "sql"
    if error.code == "read_failed":
        index = error.reply["error"].get("statement_index")
        return "sql" if type(index) is int and index == 0 else "outcome_unknown"
    if error.code in ("database_unavailable", "database_grant_denied"):
        return "io"
    return "outcome_unknown"
