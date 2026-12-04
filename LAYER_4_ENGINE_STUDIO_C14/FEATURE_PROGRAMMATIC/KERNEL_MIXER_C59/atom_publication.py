"""Publish complete Project source uploads."""

import json
import logging
import os
from contextlib import suppress
from functools import partial

import anyio
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.lifecycle_capture_wire__pub import (
    read_lifecycle_capture,
    require_capture_binding,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.native_capture_merge__pub import (
    read_capture_delta,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.native_capture_types import (
    AtomDiscoveryError,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    ATOM_PUBLICATION_PATH,
    FORMAL_PUBLICATION_PATH,
    GRAPH_PUBLICATION_PATH,
    REBUILD_PUBLICATION_PATH,
    STARTUP_PUBLICATION_PATH,
    AtomPublication,
    CaptureUpload,
    FormalPublication,
    GraphPublication,
    QueryExecutionError,
    RebuildPublication,
    StaleProjectionBasis,
    StartupPublication,
    WorkbenchUnavailableError,
)
from starlette.requests import ClientDisconnect, Request
from starlette.responses import JSONResponse
from starlette.routing import Route

from . import realization_projection
from .capture_upload import read_capture_upload
from .kernel_runtime.kernel_runtime__shared import FormalBasisRefused

_LOG = logging.getLogger(__name__)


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


def _require_failure_end(stream, error):
    if stream.readline() != b"null\n":
        raise ValueError("Incomplete Atom discovery diagnostic") from error


def _read_graph(stream):
    response = json.loads(stream.readline())
    if not isinstance(response, dict):
        raise ValueError("Invalid Realization capture response")
    return response


def _receive_startup(owner, generation, header, stream):
    submission = StartupPublication.model_validate_json(header)
    _check_binding(owner, submission)
    try:
        capture = read_lifecycle_capture(stream)
    except AtomDiscoveryError as error:
        _require_failure_end(stream, error)
        with owner._interface_lock:
            if owner._store is not None and owner._capture is None:
                owner._record_atom_failure(owner._store, None, error)
        raise
    selection = submission.selection or owner.selection
    owner._admit_projection_selection(selection)
    require_capture_binding(capture, selection, owner._inputs.status_domains)
    graph = None
    if owner._inputs.realization_options is not None:
        graph = _read_graph(stream)
    if stream.readline():
        raise ValueError("Trailing startup publication frames")

    def graph_input(store):
        facts = owner._received_graph(store, graph)
        return realization_projection.prepared_graph(
            realization_projection.source_basis(store),
            facts,
            generation=generation,
        )

    with owner._interface_lock:
        if owner._store is None or owner._capture is not None:
            raise ValueError("Startup publication is unavailable")
        if owner._store._initialized and capture.deferred_archives is not None:
            raise ValueError(
                "Retained Atom generation requires a complete startup capture"
            )
        owner.start(
            local_watcher=False,
            capture=capture,
            graph_input=graph_input,
            generation=generation,
            selection=selection,
        )
    return {"accepted": True}


def _receive_atoms(owner, generation, header, stream):
    submission = AtomPublication.model_validate_json(header)
    _check_binding(owner, submission)
    read = (
        read_capture_delta
        if submission.operation == "capture_delta"
        else read_lifecycle_capture
    )
    try:
        capture = read(stream)
    except AtomDiscoveryError as error:
        _require_failure_end(stream, error)
        capture = error
    if stream.readline():
        raise ValueError("Trailing Atom publication frames")
    return owner.publish_atoms(submission, capture, generation=generation)


def _receive_rebuild(owner, generation, header, stream):
    submission = RebuildPublication.model_validate_json(header)
    _check_binding(owner, submission)
    graph = _read_graph(stream) if submission.has_graph else None
    try:
        capture = (
            read_lifecycle_capture(stream) if submission.has_capture else None
        )
    except AtomDiscoveryError as error:
        _require_failure_end(stream, error)
        capture = error
    if stream.readline():
        raise ValueError("Trailing rebuild publication frames")
    return owner.publish_rebuild(
        submission, graph, capture, generation=generation
    )


def _receive_formal(owner, generation, header, stream, *, make_inputs):
    submission = FormalPublication.model_validate_json(header)
    selection = submission.binding.selection
    if submission.job.project != submission.instance_id:
        raise ValueError("Formal publication Project differs")
    capture = read_lifecycle_capture(stream)
    graph = (
        _read_graph(stream)
        if submission.binding.realization_options is not None
        else None
    )
    if stream.readline():
        raise ValueError("Trailing formal publication frames")

    with owner._interface_lock:
        _check_binding(owner, submission)
        store = owner._owner()
        if graph is not None:
            rows = store._connection.execute(
                """
                SELECT generation::VARCHAR FROM ops.realization_source_generation
                WHERE scope = 'realization' AND instance_id = ?
                """,
                [submission.instance_id],
            ).fetchall()
            if submission.realization_generation is None or rows != [
                (submission.realization_generation,)
            ]:
                raise StaleProjectionBasis(
                    "Formal Realization basis has changed"
                )
        prepared = (
            None
            if graph is None
            else realization_projection.prepared_graph(
                realization_projection.source_basis(store),
                owner._received_graph(store, graph),
                generation=generation,
            )
        )

        def publish_dependents(_connection, graph_state):
            facts = (
                None
                if prepared is None
                else realization_projection.publish(
                    store,
                    graph_state,
                    prepared,
                    selection=selection,
                    model_pin=submission.binding.model_pin,
                )
            )
            owner._publish_realization_metadata(
                store, capture, facts, selection=selection
            )
            return True

        receipt = owner.publish_formal_binding(
            submission.job,
            selection,
            make_inputs(submission.binding),
            capture,
            publish_dependents,
            realization_generation=submission.realization_generation,
        )
        if receipt is None:
            raise StaleProjectionBasis("Formal publication basis has changed")
        return receipt


def _receive_graph(owner, generation, header, stream):
    submission = GraphPublication.model_validate_json(header)
    _check_binding(owner, submission)
    graph = _read_graph(stream)
    if stream.readline():
        raise ValueError("Trailing Graph publication frames")
    with owner._interface_lock:
        return owner.publish_graph(submission, graph, generation=generation)


def _publication_route(path, receive, owner, database, authorized):
    async def publish(request: Request):
        if not authorized(request):
            return _error("value_error", "Publication grant denied", 403)
        try:
            with anyio.CancelScope(shield=True):
                upload = CaptureUpload.model_validate_json(
                    await request.body()
                )
                result = await anyio.to_thread.run_sync(
                    read_capture_upload,
                    database,
                    str(upload.generation),
                    lambda header, stream: receive(
                        owner, upload.generation, header, stream
                    ),
                )
        except StaleProjectionBasis as error:
            if isinstance(error, FormalBasisRefused):
                with suppress(Exception):
                    _LOG.warning(
                        "formal_publication_refused reason=%s kernel_pid=%s owner_pid=%s",
                        error.reason,
                        os.getpid(),
                        os.getppid(),
                    )
            return _error("stale_projection_basis", str(error), 409)
        except QueryExecutionError as error:
            return _error("query_error", str(error), 400)
        except WorkbenchUnavailableError as error:
            return _error("workbench_unavailable", str(error), 503)
        except (ClientDisconnect, ValueError, KeyError, TypeError) as error:
            return _error("value_error", str(error), 400)
        return JSONResponse({"result": result})

    return Route(path, publish, methods=["POST"])


def startup_publication_route(owner, database, authorized):
    return _publication_route(
        STARTUP_PUBLICATION_PATH,
        _receive_startup,
        owner,
        database,
        authorized,
    )


def atom_publication_route(owner, database, authorized):
    return _publication_route(
        ATOM_PUBLICATION_PATH, _receive_atoms, owner, database, authorized
    )


def rebuild_publication_route(owner, database, authorized):
    return _publication_route(
        REBUILD_PUBLICATION_PATH,
        _receive_rebuild,
        owner,
        database,
        authorized,
    )


def graph_publication_route(owner, database, authorized):
    return _publication_route(
        GRAPH_PUBLICATION_PATH, _receive_graph, owner, database, authorized
    )


def formal_publication_route(owner, database, authorized, make_inputs):
    return _publication_route(
        FORMAL_PUBLICATION_PATH,
        partial(_receive_formal, make_inputs=make_inputs),
        owner,
        database,
        authorized,
    )
