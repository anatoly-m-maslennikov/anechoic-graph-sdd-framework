"""Receive complete Atom facts before acquiring the publication lock."""

import json

import anyio
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.lifecycle_capture_wire__pub import (
    read_lifecycle_capture,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.native_capture_merge__pub import (
    read_capture_delta,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    ATOM_PUBLICATION_PATH,
    REBUILD_PUBLICATION_PATH,
    AtomPublication,
    CaptureUpload,
    QueryExecutionError,
    RebuildPublication,
    StaleProjectionBasis,
    WorkbenchUnavailableError,
)
from starlette.requests import ClientDisconnect, Request
from starlette.responses import JSONResponse
from starlette.routing import Route


from .capture_upload import read_capture_upload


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


def _check_binding(owner, submission):
    if (
        submission.instance_id != owner.selection.instance_id
        or submission.model_pin != owner._inputs.model_generation
    ):
        raise ValueError("Publication Project or Model binding differs")


def _receive_atoms(owner, header, stream):
    submission = AtomPublication.model_validate_json(header)
    _check_binding(owner, submission)
    read = (
        read_capture_delta
        if submission.operation == "capture_delta"
        else read_lifecycle_capture
    )
    capture = read(stream)
    if stream.readline():
        raise ValueError("Trailing Atom publication frames")
    return owner.publish_atoms(submission, capture)


def _receive_rebuild(owner, stream):
    submission = RebuildPublication.model_validate_json(stream.readline())
    _check_binding(owner, submission)
    graph = json.loads(stream.readline()) if submission.has_graph else None
    if submission.has_graph and not isinstance(graph, dict):
        raise ValueError("Invalid rebuild Graph facts")
    capture = (
        read_lifecycle_capture(stream) if submission.has_capture else None
    )
    if stream.readline():
        raise ValueError("Trailing rebuild publication frames")
    return owner.publish_rebuild(submission, graph, capture)


def _publication_route(path, receive, authorized):
    async def publish(request: Request):
        if not authorized(request):
            return _error("value_error", "Publication grant denied", 403)
        try:
            with anyio.CancelScope(shield=True):
                result = await receive(request)
        except StaleProjectionBasis as error:
            return _error("stale_projection_basis", str(error), 409)
        except QueryExecutionError as error:
            return _error("query_error", str(error), 400)
        except WorkbenchUnavailableError as error:
            return _error("workbench_unavailable", str(error), 503)
        except (ClientDisconnect, ValueError, KeyError, TypeError) as error:
            return _error("value_error", str(error), 400)
        return JSONResponse({"result": result})

    return Route(path, publish, methods=["POST"])


def atom_publication_route(owner, database, authorized):
    async def receive(request):
        upload = CaptureUpload.model_validate_json(await request.body())
        return await anyio.to_thread.run_sync(
            read_capture_upload,
            database,
            str(upload.generation),
            lambda header, stream: _receive_atoms(owner, header, stream),
        )

    return _publication_route(ATOM_PUBLICATION_PATH, receive, authorized)


def rebuild_publication_route(owner, authorized):
    async def receive(request):
        return await anyio.to_thread.run_sync(
            _receive_rebuild, owner, _RequestLines(request)
        )

    return _publication_route(REBUILD_PUBLICATION_PATH, receive, authorized)
