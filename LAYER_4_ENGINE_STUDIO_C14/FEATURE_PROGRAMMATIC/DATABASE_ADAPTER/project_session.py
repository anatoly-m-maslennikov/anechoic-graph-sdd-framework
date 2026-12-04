"""Owner-scoped SQL session on a Project's live kernel connection."""

from base64 import b64decode
from dataclasses import dataclass, field
from datetime import datetime, timezone
from itertools import islice
import json
import os
from pathlib import Path
import socket
import stat
import threading

from ._transport import RESPONSE_LIMIT, scoped_headers
from .write import KernelWriteError


@dataclass(frozen=True)
class ProjectSessionGrant:
    database_path: Path
    socket_path: Path
    instance_id: str
    token: str = field(repr=False)
    operations = ("session",)
    component = "C59"

    def encode(self):
        return json.dumps({
            "database": str(self.database_path), "socket": str(self.socket_path),
            "instance_id": self.instance_id, "token": self.token,
        })

    @classmethod
    def parse(cls, text, instance_id):
        value = json.loads(text)
        if (
            not isinstance(value, dict)
            or set(value) != {"database", "socket", "instance_id", "token"}
            or any(not isinstance(item, str) for item in value.values())
            or value["instance_id"] != instance_id
        ):
            raise ValueError("Invalid Project SQL session binding")
        database, endpoint = Path(value["database"]), Path(value["socket"])
        token = value["token"]
        if (
            not database.is_absolute()
            or database.resolve(strict=True) != database
            or not endpoint.is_absolute()
            or endpoint.parent.resolve(strict=True) != endpoint.parent
            or len(token) < 32
            or any(not char.isascii() or not (char.isalnum() or char in "-_") for char in token)
        ):
            raise ValueError("Invalid Project SQL session paths or credential")
        info = endpoint.lstat()
        parent = endpoint.parent.stat()
        if (
            not stat.S_ISSOCK(info.st_mode)
            or info.st_uid != os.getuid()
            or parent.st_uid != os.getuid()
            or parent.st_mode & 0o077
        ):
            raise ValueError("Project SQL session socket is unavailable")
        return cls(database, endpoint, instance_id, token)


def _encode_parameter(value):
    if isinstance(value, bytes):
        return {"$binary": value.hex()}
    if isinstance(value, datetime):
        zoned = value.utcoffset() is not None
        origin = datetime(1970, 1, 1, tzinfo=timezone.utc if zoned else None)
        delta = value - origin
        micros = (delta.days * 86400 + delta.seconds) * 1_000_000 + delta.microseconds
        return {"$timestamptz" if zoned else "$timestamp": micros}
    if isinstance(value, (list, tuple)):
        return [_encode_parameter(item) for item in value]
    if isinstance(value, dict):
        return {key: _encode_parameter(item) for key, item in value.items()}
    return value


def _decode_cell(kind, value):
    if value is None:
        return None
    if kind == 18:
        if not isinstance(value, str) or not value.startswith("base64:"):
            raise ValueError("Invalid Project BLOB result")
        return b64decode(value.removeprefix("base64:"), validate=True)
    if kind in {12, 20, 21, 22, 31}:
        return datetime.fromisoformat(value)
    if kind in {5, 9, 16, 32} and isinstance(value, str):
        return int(value)
    return value


class ProjectConnection:
    """Use one kernel connection until closed. Closing abandons open work."""

    def __init__(self, socket_path, instance_id, *, credential):
        operations, headers = scoped_headers(
            socket_path, instance_id, credential, {"C59"}
        )
        if operations != ("session",) or any(
            "\r" in value or "\n" in value for value in headers.values()
        ):
            raise ValueError("Project session credential scope denied")
        self._lock = threading.RLock()
        self._address = (socket_path, instance_id, credential)
        self._rows = iter(())
        self.description = None
        self._socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self._reader = self._socket.makefile("rb")
        self._closed = False
        try:
            payload = json.dumps({"instance_id": instance_id}).encode()
            request = (
                "POST /database/session HTTP/1.1\r\n"
                "Host: private\r\n"
                "Content-Type: application/json\r\n"
                f"Content-Length: {len(payload)}\r\n"
                + "".join(f"{key}: {value}\r\n" for key, value in headers.items())
                + "\r\n"
            ).encode("ascii")
            self._socket.connect(str(socket_path))
            self._socket.sendall(request + payload)
            if self._reader.readline(4096) != b"HTTP/1.1 200 OK\r\n":
                raise KernelWriteError(
                    "Project SQL session refused", outcome_unknown=False
                )
            if (
                self._reader.readline(4096) != b"Content-Length: 0\r\n"
                or self._reader.readline(4096) != b"\r\n"
            ):
                raise ValueError("Invalid Project session response")
        except BaseException:
            self.close()
            raise

    def _request(self, operation, **arguments):
        payload = json.dumps(
            {"operation": operation, **arguments}, ensure_ascii=False,
            allow_nan=False,
        ).encode() + b"\n"
        if len(payload) > RESPONSE_LIMIT:
            raise ValueError("Project session request exceeds limit")
        with self._lock:
            if self._closed:
                raise ValueError("Project SQL session is closed")
            try:
                self._socket.sendall(payload)
                frame = self._reader.readline(RESPONSE_LIMIT + 1)
                if not frame.endswith(b"\n") or len(frame) > RESPONSE_LIMIT:
                    raise ValueError("Invalid Project session frame")
                result = json.loads(frame)
                if (
                    isinstance(result, dict) and set(result) == {"result"}
                    and isinstance(result["result"], dict)
                ):
                    return result["result"]
                if isinstance(result, dict) and set(result) == {"error"}:
                    fault = result["error"]
                    if (
                        isinstance(fault, dict) and set(fault) == {"code", "message"}
                        and isinstance(fault["code"], str)
                        and isinstance(fault["message"], str)
                    ):
                        raise KernelWriteError(fault["message"], receipt=fault)
                raise ValueError("Invalid Project session result")
            except (OSError, ValueError) as error:
                self.close()
                raise KernelWriteError(
                    "Project SQL session outcome is unknown"
                ) from error

    def begin(self):
        self._request("begin")

    def commit(self):
        self._request("commit")

    def rollback(self):
        self._request("rollback")

    def execute(self, sql, parameters=()):
        statement = sql.strip().removesuffix(";").upper()
        transactions = {
            "BEGIN": "begin", "BEGIN TRANSACTION": "begin",
            "BEGIN TRANSACTION READ ONLY": "begin_read_only",
            "COMMIT": "commit", "ROLLBACK": "rollback",
        }
        if not parameters and statement in transactions:
            command = transactions[statement]
            self._request(command)
            self._rows = iter(())
            self.description = None
            return self
        with self._lock:
            value = self._request(
                "execute", sql=sql, parameters=_encode_parameter(list(parameters)),
            )
            columns, types, rows = value["columns"], value["types"], value["rows"]
            if (
                not isinstance(columns, list)
                or any(not isinstance(name, str) for name in columns)
                or not isinstance(types, list)
                or len(types) != len(columns)
                or any(type(kind) is not int for kind in types)
                or not isinstance(rows, list)
                or any(not isinstance(row, list) or len(row) != len(columns) for row in rows)
            ):
                self.close()
                raise KernelWriteError("Invalid Project SQL result")
            self.description = [
                (name, None, None, None, None, None, None) for name in columns
            ]
            self._rows = (
                tuple(_decode_cell(kind, item) for kind, item in zip(types, row, strict=True))
                for row in rows
            )
            return self

    def admit_select(self, sql):
        try:
            self._request("admit_select", sql=sql)
        except KernelWriteError as error:
            if error.receipt.get("code") == "query_error":
                raise ValueError("public SQL must contain exactly one native SELECT statement") from error
            raise

    def execute_producer_write(self, sql, parameters):
        self._request(
            "producer_write", sql=sql, parameters=_encode_parameter(parameters),
        )

    def executemany(self, sql, parameters):
        for row in parameters:
            self.execute(sql, row)
        return self

    def cursor(self):
        path, instance, credential = self._address
        return type(self)(path, instance, credential=credential)

    def fetchone(self):
        return next(self._rows, None)

    def fetchmany(self, size=1):
        return list(islice(self._rows, size))

    def fetchall(self):
        return list(self._rows)

    def close(self):
        with self._lock:
            if not self._closed:
                self._closed = True
                self._reader.close()
                self._socket.close()
