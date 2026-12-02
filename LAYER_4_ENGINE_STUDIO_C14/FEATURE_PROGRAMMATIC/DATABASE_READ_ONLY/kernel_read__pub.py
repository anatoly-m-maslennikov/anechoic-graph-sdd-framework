"""Send SELECT requests to the Project's read-only Kernel endpoint."""

from contextlib import closing
from dataclasses import field
from http.client import HTTPConnection, HTTPException
import json
import socket

from pydantic.dataclasses import dataclass


_RESPONSE_LIMIT = 8 * 1024 * 1024


class KernelReadError(RuntimeError):
    def __init__(self, message, *, code=None):
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class DatabaseGrant:
    component: str
    instance_id: str
    token: str = field(repr=False)

    def headers(self, instance_id):
        if (
            self.component in {"C21", "C46"}
            or self.instance_id != instance_id
            or not self.token
        ):
            raise ValueError("Database grant binding denied")
        return {
            "X-Anechoic-Component": self.component,
            "Authorization": f"Bearer {self.token}",
        }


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
    def __init__(self, socket_path, instance_id, *, timeout=None, grant=None):
        self.socket_path = socket_path
        self.instance_id = instance_id
        self.timeout = timeout
        self.grant = grant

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

    def atom_basis(self, scope):
        return self._read(
            {"instance_id": self.instance_id, "scope": scope},
            path="/database/atom-basis",
        )

    def rebuild_basis(self, target):
        return self._read(
            {"instance_id": self.instance_id, "target": target},
            path="/database/rebuild-basis",
        )

    def atom_audit_basis(self, mode, *, cursor=None):
        payload = {"instance_id": self.instance_id, "mode": mode}
        if cursor is not None:
            job_id, after = cursor
            payload.update(job_id=job_id, after=after)
        return self._read(payload, path="/database/atom-audit-basis")

    def lifecycle_catalog(self):
        return self._read(
            {"instance_id": self.instance_id},
            path="/database/lifecycle-catalog",
        )["rows"]

    def lifecycle_atom_path(self, generation, reference):
        return self._read(
            {
                "instance_id": self.instance_id,
                "catalog_generation": generation,
                "atom_id": reference.atom_id,
                "version": reference.version,
                "draft": reference.draft,
            },
            path="/database/lifecycle-atom-path",
        )["rows"]

    def _read(self, payload, *, path="/database/read"):
        request = json.dumps(payload)
        headers = {"Content-Type": "application/json"}
        if self.grant is not None:
            try:
                headers.update(self.grant.headers(self.instance_id))
            except ValueError as error:
                raise KernelReadError(str(error)) from error
        try:
            status, raw = post_json(
                self.socket_path,
                self.timeout,
                path,
                request,
                headers,
            )
            if len(raw) > _RESPONSE_LIMIT:
                raise KernelReadError(
                    "Kernel read response exceeds the lifecycle limit"
                )
            result = json.loads(raw)
            if not isinstance(result, dict):
                raise ValueError("Invalid response envelope")
            if status != 200 or "error" in result:
                fault = result.get("error", {})
                if not isinstance(fault, dict):
                    raise ValueError("Invalid error envelope")
                raise KernelReadError(
                    str(fault.get("message", "Kernel read failed")),
                    code=fault.get("code"),
                )
            value = result["result"]
            if not isinstance(value, dict):
                raise ValueError("Invalid result")
            return value
        except (
            HTTPException,
            OSError,
            ValueError,
            TypeError,
            KeyError,
        ) as error:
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
