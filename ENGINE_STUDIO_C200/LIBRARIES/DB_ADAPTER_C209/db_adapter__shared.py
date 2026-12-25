"""Private C209 Stage 1 forwarding to the C202 DB Server.

The Runtime issues the bearer and admits the immutable scope; this module neither
selects database files nor manufactures grants. SQL forwarding requires an
independent C202 statement authority and is not enabled by lifecycle grants.
"""

import json
import socket
from dataclasses import field
from http.client import HTTPConnection, HTTPException
from pathlib import Path

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

from ._c209_receipt import write_receipt_matches
from ._c209_request import rows as _rows
from .open_read.open_read__shared import open_read  # pyright: ignore[reportMissingImports]
from .open_write.open_write__shared import open_write  # pyright: ignore[reportMissingImports]
from .provision_database.provision_database__shared import provision_database  # pyright: ignore[reportMissingImports]
from .read_sql.read_sql__shared import read_sql  # pyright: ignore[reportMissingImports]
from .write_sql.write_sql__shared import write_sql  # pyright: ignore[reportMissingImports]

_WRITE_FAILURES_WITH_IDENTITY = frozenset(
    {
        "transaction_aborted",
        "table_write_failed",
        "write_connection_busy",
        "commit_outcome_unknown",
    }
)
_WRITE_REFUSALS = frozenset(
    {"invalid_input", "database_grant_denied", "database_unavailable"}
)


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class AdmissionContext:
    project: str
    runtime: str
    instance_id: str
    database: str
    storage_id: str
    target: str
    operation: str
    authority_ref: str
    original_component: str = field(kw_only=True)

    def __post_init__(self):
        if any(
            not isinstance(value, str) or not value
            for value in vars(self).values()
        ):
            raise ValueError("Invalid C209 admission context")


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class BatchAdmissionContext(AdmissionContext):
    """Separately granted internal batch scope, never inferred from RW access."""


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class Connection:
    invocation_id: str
    database: str
    storage_id: str
    project: str
    runtime: str
    instance_id: str
    connection_id: str
    mode: str
    original_component: str
    _owner: object = field(repr=False, compare=False)

    def receipt(self):
        return {
            key: getattr(self, key)
            for key in (
                "invocation_id",
                "database",
                "storage_id",
                "project",
                "runtime",
                "instance_id",
                "connection_id",
                "mode",
                "original_component",
            )
        }


class DatabaseCallError(Exception):
    """A correlated, complete C202 failure response (not a transport guess)."""

    def __init__(self, reply):
        self.reply = reply
        self.code = reply["error"]["code"]
        self.invocation_id = reply["invocation_id"]
        super().__init__(self.code)


class DatabaseNotDispatched(Exception):
    """Connection failed before any request could be dispatched."""


class DatabaseOutcomeUnknown(Exception):
    """The write outcome is uncertain; do not retry provision or write."""

    def __init__(self, message, *, reply=None):
        self.reply = reply
        super().__init__(message)


class DatabaseUnavailable(Exception):
    """A read/open reply was unavailable or invalid."""


class _SocketHTTP(HTTPConnection):
    def __init__(self, path):
        super().__init__("private", timeout=None)
        self.path = str(path)
        self.connected = False

    def connect(self):
        stream = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        stream.setblocking(True)
        try:
            stream.connect(self.path)
        except OSError:
            stream.close()
            raise
        self.sock = stream
        self.connected = True


def _text(value):
    return isinstance(value, str) and bool(value)


def _check_write_failure(reply, error, request):
    transaction_id = request["execution"]["transaction_id"]
    connection_id = request["connection_id"]
    code = error["code"]
    if code in _WRITE_FAILURES_WITH_IDENTITY:
        if (
            error.get("transaction_id") != transaction_id
            or error.get("connection_id") != connection_id
        ):
            raise ValueError("C202 did not settle this exact write")
    elif code not in _WRITE_REFUSALS:
        raise ValueError("Unrecognized C202 write failure")
    for identity in (reply, error):
        if (
            identity.get("transaction_id", transaction_id) != transaction_id
            or identity.get("connection_id", connection_id) != connection_id
        ):
            raise ValueError("Uncorrelated C202 write failure")
    if code == "commit_outcome_unknown":
        raise DatabaseOutcomeUnknown(
            "C202 commit outcome unknown", reply=reply
        )


class C209Adapter:
    """One Runtime-issued C209 credential and one admitted database scope."""

    def __init__(
        self,
        socket_path,
        context: AdmissionContext,
        *,
        credential,
        server_instance,
    ):
        path = Path(socket_path)
        if (
            type(context) is not AdmissionContext
            or not path.is_absolute()
            or credential.socket_path != path
            or credential.instance_id != context.instance_id
            or credential.component != "C209"
            or not _text(server_instance)
            or not _text(credential.token)
            or "\r" in credential.token
            or "\n" in credential.token
            or not isinstance(credential.operations, tuple)
            or any(not _text(op) for op in credential.operations)
            or len(set(credential.operations)) != len(credential.operations)
        ):
            raise ValueError("C209 credential binding denied")
        self._path = path
        self._context = context
        self._credential = credential
        self._server_instance = server_instance
        self._owner = object()

    def _scope(self, context, invocation_id):
        if not _text(invocation_id):
            raise ValueError("Invalid C209 invocation")
        return {
            **{
                key: getattr(context, key)
                for key in (
                    "project",
                    "runtime",
                    "instance_id",
                    "database",
                    "storage_id",
                    "target",
                    "operation",
                    "authority_ref",
                    "original_component",
                )
            },
            "invocation_id": invocation_id,
        }

    def _raise_failure(self, endpoint, reply, request):
        error = reply.get("error")
        if (
            reply.get("invocation_id") != request["invocation_id"]
            or not isinstance(error, dict)
            or not _text(error.get("code"))
            or not isinstance(error.get("message"), str)
        ):
            raise ValueError("Uncorrelated C202 failure")
        code = error["code"]
        if (code == "create_cleanup_failed" or "receipt" in error) and (
            endpoint != "/create_database"
            or code != "create_cleanup_failed"
            or not self._valid_create(error.get("receipt"), request)
        ):
            raise ValueError("Invalid C202 cleanup receipt")
        if (
            endpoint == "/execute_query"
            and request["execution"]["kind"] == "transaction"
        ):
            _check_write_failure(reply, error, request)
        raise DatabaseCallError(reply)

    def _call(self, endpoint, request, *, effectful, verify):
        if endpoint.removeprefix("/") not in self._credential.operations:
            raise ValueError("C209 operation denied")
        try:
            payload = json.dumps(
                request, allow_nan=False, separators=(",", ":")
            )
        except (TypeError, ValueError) as exc:
            raise ValueError("Invalid C209 JSON request") from exc
        connection = _SocketHTTP(self._path)
        try:
            connection.request(
                "POST",
                endpoint,
                body=payload.encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "X-Anechoic-Component": "C209",
                    "Authorization": "Bearer " + self._credential.token,
                },
            )
            response = connection.getresponse()
            raw = response.read()
            reply = json.loads(raw)
            if not isinstance(reply, dict):
                raise ValueError("Invalid C202 reply")
            invocation_id = request["invocation_id"]
            if not 200 <= response.status < 300:
                self._raise_failure(endpoint, reply, request)
            if reply.get("invocation_id") != invocation_id or not verify(
                reply, request
            ):
                raise ValueError("Uncorrelated C202 success")
            return reply
        except DatabaseCallError, DatabaseOutcomeUnknown:
            raise
        except (OSError, HTTPException, ValueError) as exc:
            if not connection.connected:
                raise DatabaseNotDispatched(
                    "C202 connection was not established"
                ) from exc
            kind = DatabaseOutcomeUnknown if effectful else DatabaseUnavailable
            raise kind("C202 reply unavailable or invalid") from exc
        finally:
            connection.close()

    def _valid_create(self, reply, request):
        return (
            isinstance(reply, dict)
            and reply.get("invocation_id") == request["invocation_id"]
            and reply.get("database") == request["database"]
            and reply.get("server_instance") == self._server_instance
        )

    def _connection(self, reply, request, mode):
        return (
            all(
                reply.get(key) == request[key]
                for key in (
                    "invocation_id",
                    "database",
                    "storage_id",
                    "project",
                    "runtime",
                    "instance_id",
                    "original_component",
                )
            )
            and reply.get("mode") == mode
            and _text(reply.get("connection_id"))
        )

    def provision_database(self, invocation_id):
        return provision_database(self, invocation_id)

    def _open(self, invocation_id, mode):
        request = {**self._scope(self._context, invocation_id), "mode": mode}
        reply = self._call(
            "/open_database",
            request,
            effectful=False,
            verify=lambda result, sent: self._connection(result, sent, mode),
        )
        return Connection(
            **{
                key: reply[key]
                for key in (
                    "invocation_id",
                    "database",
                    "storage_id",
                    "project",
                    "runtime",
                    "instance_id",
                    "connection_id",
                    "mode",
                    "original_component",
                )
            },
            _owner=self._owner,
        )

    def open_read(self, invocation_id):
        return open_read(self, invocation_id)

    def open_write(self, invocation_id):
        return open_write(self, invocation_id)

    def _check_handle(self, handle, mode):
        scope = self._context
        if (
            not isinstance(handle, Connection)
            or handle._owner is not self._owner
            or handle.mode != mode
            or not _text(handle.connection_id)
            or any(
                getattr(handle, key) != getattr(scope, key)
                for key in (
                    "database",
                    "storage_id",
                    "project",
                    "runtime",
                    "instance_id",
                    "original_component",
                )
            )
        ):
            raise ValueError("C209 connection binding denied")

    def _execute_context(self, context):
        if context is None:
            return self._context
        if type(context) is not AdmissionContext or any(
            getattr(context, key) != getattr(self._context, key)
            for key in (
                "project",
                "runtime",
                "instance_id",
                "database",
                "storage_id",
                "target",
                "original_component",
            )
        ):
            raise ValueError("C209 execute grant denied")
        return context

    def read_sql(
        self, handle, invocation_id, sql, parameters=(), *, context=None
    ):
        return read_sql(
            self, handle, invocation_id, sql, parameters, context=context
        )

    def _write(
        self, handle, invocation_id, transaction_id, statements, context
    ):
        self._check_handle(handle, "RW")
        if (
            not _text(transaction_id)
            or not transaction_id.strip()
            or not statements
        ):
            raise ValueError("Invalid C209 transaction")
        request = {
            **self._scope(context, invocation_id),
            "connection_id": handle.connection_id,
            "execution": {
                "kind": "transaction",
                "transaction_id": transaction_id,
                "statements": statements,
            },
        }

        def verify(reply, sent):
            outcome = reply.get("outcome")
            results = reply.get("results")
            if not isinstance(outcome, dict):
                return False
            connection_id = outcome.get("connection_id")
            received_tx = outcome.get("transaction_id")
            commit_id = outcome.get("commit_id")
            settlement = outcome.get("settlement")
            return (
                isinstance(connection_id, str)
                and isinstance(received_tx, str)
                and isinstance(commit_id, str)
                and isinstance(settlement, str)
                and write_receipt_matches(
                    handle.connection_id,
                    transaction_id,
                    connection_id,
                    received_tx,
                    commit_id,
                    settlement,
                )
                and isinstance(results, list)
                and len(results) == len(statements)
                and all(item is None or _rows(item) for item in results)
            )

        return self._call(
            "/execute_query", request, effectful=True, verify=verify
        )

    def write_sql(
        self,
        handle,
        invocation_id,
        transaction_id,
        sql=None,
        parameters=(),
        *,
        context=None,
        statements=None,
        batch_context=None,
    ):
        return write_sql(
            self,
            handle,
            invocation_id,
            transaction_id,
            sql,
            parameters,
            context=context,
            statements=statements,
            batch_context=batch_context,
        )

    def _execute_batch_context(self, batch_context):
        """Only an independently issued grant may select write_sql's batch path."""
        if (
            type(batch_context) is not BatchAdmissionContext
            or "execute_query_batch" not in self._credential.operations
            or batch_context.authority_ref == self._context.authority_ref
            or any(
                getattr(batch_context, key) != getattr(self._context, key)
                for key in (
                    "project",
                    "runtime",
                    "instance_id",
                    "database",
                    "storage_id",
                    "target",
                    "original_component",
                )
            )
        ):
            raise ValueError("C209 batch grant denied")
        return batch_context

    def internal_batch(
        self,
        handle,
        invocation_id,
        transaction_id,
        statements,
        *,
        batch_context: BatchAdmissionContext,
    ):
        """Compatibility wrapper for the admitted batch path of write_sql."""
        return self.write_sql(
            handle,
            invocation_id,
            transaction_id,
            statements=statements,
            batch_context=batch_context,
        )
