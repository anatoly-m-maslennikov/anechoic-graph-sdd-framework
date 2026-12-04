"""Read protocol and legacy read compatibility."""

from http.client import HTTPException
import json

from . import _transport


class KernelReadError(RuntimeError):
    def __init__(self, message, *, code=None):
        super().__init__(message)
        self.code = code


class _StreamSequence:
    def __init__(self):
        self.state = "start"
        self.count = 0
        self.width = None

    def accept(self, frame):
        if not isinstance(frame, dict):
            raise KernelReadError("Invalid Kernel query stream frame")
        kind = frame.get("type")
        if (
            self.state == "start"
            and kind == "columns"
            and set(frame) == {"type", "columns"}
            and isinstance(frame["columns"], list)
        ):
            self.state, self.width = "rows", len(frame["columns"])
            return False
        if (
            self.state == "rows"
            and kind == "row"
            and set(frame) == {"type", "values"}
            and isinstance(frame["values"], list)
            and len(frame["values"]) == self.width
        ):
            self.count += 1
            return False
        if (
            self.state == "rows"
            and kind == "done"
            and set(frame) == {"type", "row_count"}
            and type(frame["row_count"]) is int
            and frame["row_count"] == self.count
        ):
            self.state = "done"
            return True
        if (
            self.state in {"start", "rows"}
            and kind == "error"
            and set(frame) == {"type", "code", "message"}
            and isinstance(frame["code"], str)
            and isinstance(frame["message"], str)
        ):
            self.state = "done"
            return True
        raise KernelReadError("Invalid Kernel query stream sequence")


class ReadProtocol:
    def __init__(self, socket_path, instance_id, *, headers=None):
        self.socket_path = socket_path
        self.instance_id = instance_id
        self._headers = {"Content-Type": "application/json", **(headers or {})}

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

    def query_operation(self, operation, args, kwargs):
        return self._read(
            {
                "instance_id": self.instance_id,
                "operation": operation,
                "args": args,
                "kwargs": kwargs,
            },
            path="/database",
        )

    async def astream_query(self, sql, options):
        """Read one cancellable query stream with a terminal receipt."""
        request = json.dumps(
            {
                "instance_id": self.instance_id,
                "operation": "run",
                "args": [sql],
                "kwargs": options,
            }
        )
        try:
            async with _transport.post_query_stream_async(
                self.socket_path, "/database", request, self._headers
            ) as response:
                sequence = _StreamSequence()
                while True:
                    line = await response.readline()
                    if not line:
                        raise KernelReadError(
                            "Kernel query stream ended without a terminal receipt"
                        )
                    if len(
                        line
                    ) > _transport.RESPONSE_LIMIT or not line.endswith(b"\n"):
                        raise KernelReadError(
                            "Kernel query stream frame exceeds limit"
                        )
                    frame = json.loads(line)
                    if sequence.accept(frame):
                        if await response.read(1):
                            raise KernelReadError(
                                "Data followed the Kernel query terminal"
                            )
                        if frame["type"] == "error":
                            raise KernelReadError(
                                frame["message"], code=frame["code"]
                            )
                        yield frame
                        return
                    yield frame
        except (HTTPException, OSError, ValueError, TypeError) as error:
            raise KernelReadError(
                "Cannot read the admitted query stream"
            ) from error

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
        try:
            status, raw = _transport.post_json(
                self.socket_path,
                path,
                request,
                self._headers,
            )
            if len(raw) > _transport.RESPONSE_LIMIT:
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


class KernelRead:
    """Current read compatibility with no selected Runtime credential."""

    def __init__(self, socket_path, instance_id):
        self.instance_id = instance_id
        self._reader = ReadProtocol(socket_path, instance_id)

    def select(self, sql):
        return self._reader.select(sql)

    def _spec_page(self, manifest_sha256, generation, position=0, offset=0):
        return self._reader._spec_page(
            manifest_sha256, generation, position, offset
        )


def read_spec_page(
    socket_path,
    instance_id,
    manifest_sha256,
    generation,
    position=0,
    offset=0,
):
    """Read a bounded page of a Project's committed Spec generation."""
    try:
        return KernelRead(socket_path, instance_id)._spec_page(
            manifest_sha256, generation, position, offset
        )
    except KernelReadError as error:
        raise ValueError(str(error)) from error
