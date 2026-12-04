"""Owner-scoped SQL session on a Project's live kernel connection."""

from itertools import islice
import json
import socket
import threading

from ._transport import RESPONSE_LIMIT, scoped_headers
from .write import KernelWriteError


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
        if not parameters and statement in {"BEGIN", "BEGIN TRANSACTION", "COMMIT", "ROLLBACK"}:
            command = {"BEGIN TRANSACTION": "begin"}.get(statement, statement.lower())
            self._request(command)
            self._rows = iter(())
            self.description = None
            return self
        with self._lock:
            value = self._request("execute", sql=sql, parameters=list(parameters))
            columns, rows = value["columns"], value["rows"]
            if (
                not isinstance(columns, list)
                or any(not isinstance(name, str) for name in columns)
                or not isinstance(rows, list)
                or any(not isinstance(row, list) or len(row) != len(columns) for row in rows)
            ):
                self.close()
                raise KernelWriteError("Invalid Project SQL result")
            self.description = [
                (name, None, None, None, None, None, None) for name in columns
            ]
            self._rows = iter(map(tuple, rows))
            return self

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
