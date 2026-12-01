"""Send SELECT requests to the Project's read-only Kernel endpoint."""

from contextlib import closing
from http.client import HTTPConnection
import json
import socket


_RESPONSE_LIMIT = 8 * 1024 * 1024


class KernelReadError(RuntimeError):
    pass


class _Connection(HTTPConnection):
    def __init__(self, path, timeout):
        super().__init__("private", timeout=timeout)
        self.path = str(path)

    def connect(self):
        stream = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            stream.settimeout(self.timeout)
            stream.connect(self.path)
        except OSError:
            stream.close()
            raise
        self.sock = stream


def post_json(socket_path, timeout, path, request, headers):
    """Post a JSON body over the private Kernel socket."""
    with closing(_Connection(socket_path, timeout)) as connection:
        connection.request("POST", path, request, headers)
        response = connection.getresponse()
        return response.status, response.read(_RESPONSE_LIMIT + 1)


class KernelRead:
    def __init__(self, socket_path, instance_id, *, timeout=None):
        self.socket_path = socket_path
        self.instance_id = instance_id
        self.timeout = timeout

    def _spec_page(self, manifest_sha256, generation, position=0, offset=0):
        """Read a page of one committed Beta Spec staging generation."""
        return self._read(
            {
                "instance_id": self.instance_id,
                "manifest_sha256": manifest_sha256,
                "spec_generation": generation,
                "position": position,
                "offset": offset,
            }
        )

    def select(self, sql):
        rows = self._read({"instance_id": self.instance_id, "sql": sql}).get(
            "rows"
        )
        if not isinstance(rows, list) or any(
            not isinstance(row, list) for row in rows
        ):
            raise KernelReadError("Kernel returned invalid read rows")
        return rows

    def _read(self, payload):
        request = json.dumps(payload)
        try:
            status, raw = post_json(
                self.socket_path,
                self.timeout,
                "/database/read",
                request,
                {"Content-Type": "application/json"},
            )
            if len(raw) > _RESPONSE_LIMIT:
                raise KernelReadError(
                    "Kernel read response exceeds the lifecycle limit"
                )
            result = json.loads(raw)
            if status != 200 or "error" in result:
                raise KernelReadError(
                    str(
                        result.get("error", {}).get(
                            "message", "Kernel read failed"
                        )
                    )
                )
            value = result["result"]
            if not isinstance(value, dict):
                raise ValueError("Invalid result")
            return value
        except (OSError, ValueError, TypeError, KeyError) as error:
            raise KernelReadError(
                "Cannot read the admitted Project from the Kernel"
            ) from error


def read_spec_page(
    socket_path,
    instance_id,
    manifest_sha256,
    generation,
    position=0,
    offset=0,
    *,
    timeout=None,
):
    """Read a bounded page of a Project's committed Spec generation."""
    try:
        return KernelRead(
            socket_path, instance_id, timeout=timeout
        )._spec_page(manifest_sha256, generation, position, offset)
    except KernelReadError as error:
        raise ValueError(str(error)) from error
