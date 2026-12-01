"""Receive complete Atom facts before acquiring the publication lock."""

import anyio
from starlette.requests import ClientDisconnect, Request
from starlette.responses import JSONResponse
from starlette.routing import Route

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.lifecycle_capture_wire__pub import (
    read_lifecycle_capture,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.native_capture_merge__pub import (
    read_capture_delta,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    ATOM_PUBLICATION_PATH,
    AtomPublication,
    StaleProjectionBasis,
    WorkbenchUnavailableError,
)


class _RequestLines:
    def __init__(self, request):
        self._chunks = aiter(request.stream())
        self._buffer = bytearray()
        self._offset = 0

    def readline(self):
        while True:
            end = self._buffer.find(b"\n", self._offset)
            if end >= 0:
                line = bytes(self._buffer[self._offset : end + 1])
                self._offset = end + 1
                return line
            del self._buffer[: self._offset]
            self._offset = 0
            chunk = anyio.from_thread.run(anext, self._chunks, b"")
            if not chunk:
                if self._buffer:
                    raise ValueError("Incomplete Atom publication frame")
                return b""
            self._buffer.extend(chunk)

    def __iter__(self):
        return iter(self.readline, b"")


def _error(code, message, status):
    return JSONResponse(
        {"error": {"code": code, "message": message}}, status_code=status
    )


def _receive(owner, request):
    stream = _RequestLines(request)
    submission = AtomPublication.model_validate_json(stream.readline())
    if (
        submission.instance_id != owner.selection.instance_id
        or submission.model_pin != owner._inputs.model_generation
    ):
        raise ValueError("Atom publication Project or Model binding differs")
    read = (
        read_capture_delta
        if submission.operation == "capture_delta"
        else read_lifecycle_capture
    )
    capture = read(stream)
    if stream.readline():
        raise ValueError("Trailing Atom publication frames")
    return owner.publish_atoms(submission, capture)


def atom_publication_route(owner, authorized):
    async def publish_atoms(request: Request):
        if not authorized(request):
            return _error("value_error", "Atom publication grant denied", 403)
        try:
            with anyio.CancelScope(shield=True):
                result = await anyio.to_thread.run_sync(
                    _receive, owner, request
                )
        except StaleProjectionBasis as error:
            return _error("stale_projection_basis", str(error), 409)
        except WorkbenchUnavailableError as error:
            return _error("workbench_unavailable", str(error), 503)
        except (ClientDisconnect, ValueError, KeyError, TypeError) as error:
            return _error("value_error", str(error), 400)
        return JSONResponse({"result": result})

    return Route(ATOM_PUBLICATION_PATH, publish_atoms, methods=["POST"])
