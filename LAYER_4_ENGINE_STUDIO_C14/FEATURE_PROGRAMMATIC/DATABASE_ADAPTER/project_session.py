"""Owner-scoped SQL session on a Project's live kernel connection."""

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
        return self._request("execute", sql=sql, parameters=list(parameters))

    def close(self):
        with self._lock:
            if not self._closed:
                self._closed = True
                self._reader.close()
                self._socket.close()
