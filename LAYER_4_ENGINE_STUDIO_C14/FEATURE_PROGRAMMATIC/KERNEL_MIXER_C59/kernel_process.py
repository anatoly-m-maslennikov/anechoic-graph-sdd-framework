"""Serve one pinned Project's Kernel through a private Unix socket."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import json
from functools import partial
from secrets import compare_digest
from copy import deepcopy
from dataclasses import replace
import logging
import inspect
import os
from pathlib import Path
import stat
import sys
import threading

import anyio
from pydantic import BaseModel, ConfigDict, JsonValue
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, StreamingResponse
from starlette.routing import Route
import uvicorn

from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    ExplicitBlockingRuntimeFailure,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.structure.structure__shared import (
    read_structure,
)
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    open_model_binding,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    select_project as _selection,
)

from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    DATABASE_OPERATIONS,
    DATABASE_PATH,
    HEALTH_PATH,
    LIFECYCLE_REQUEST_PATH,
    QueryExecutionError,
    WorkbenchUnavailableError,
)
from .native_query_runtime import NativeQueryInputs
from .native_service_owner import NativeQueryOwner
from .kernel_query.query_database.query_database__shared import (
    sql_read_route,
    sql_write_route,
)
from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout

_LOG = logging.getLogger(__name__)


def _with_storage_defaults(selection, workbench, journal):
    if workbench is None and journal is None:
        return selection
    parameters = deepcopy(selection.parameters)
    runtime = parameters.setdefault("runtime", {})
    if isinstance(runtime, dict):
        console = (
            "iwe_console"
            if "iwe_console" in runtime or "workbench" not in runtime
            else "workbench"
        )
        for name, storage in ((console, workbench), ("journal", journal)):
            if storage is None:
                continue
            section = runtime.setdefault(name, {})
            if isinstance(section, dict):
                section.setdefault("storage", storage)
    return replace(selection, parameters=parameters)


def _inputs(model):
    extensions = os.environ.get("ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY")
    return NativeQueryInputs(
        model.validate_manifest,
        model.relation_types,
        model.inverses,
        extension_directory=Path(extensions) if extensions else None,
        require_atom_state=model.requires_atom_state,
        require_atom_header=model.requires_atom_header,
        ticket_labels=model.ticket_labels,
        require_manifest_summary=model.declares_summary("Project Manifest"),
        status_domains=model.status_domains,
        model_generation=model.generation_pin,
    )


@contextmanager
def _owner(args):
    generation = Path(args.model_generation)
    snapshot = Path(args.structure_snapshot)
    expected_parent = (
        Path(args.project_root) / ".anechoic_tmp/manifest_runtime"
    )
    if (
        not generation.is_absolute()
        or generation.resolve(strict=True) != generation
        or generation.parent != expected_parent
        or snapshot != generation / "structure.json"
        or snapshot.resolve(strict=True) != snapshot
    ):
        raise ValueError("Invalid Model generation binding")
    with open_model_binding(
        generation, args.model_sha256, args.model_descriptor_sha256
    ) as model:
        current = _selection(args, model)
        structure = read_structure(snapshot)
        if (
            structure.model_sha256 != model.fingerprint
            or structure.project["sha256"] != current.manifest_sha256
            or structure.project["ref"] != current.manifest_ref
        ):
            raise ValueError("Project or Model binding changed")
        current = _with_storage_defaults(
            current,
            args.default_workbench_storage,
            args.default_journal_storage,
        )
        owner = NativeQueryOwner(
            replace(current, structure_snapshot=snapshot), _inputs(model)
        )
        try:
            owner.start()
            yield owner
        finally:
            _close_owner(owner)


def _close_owner(owner):
    errors = []

    def close():
        try:
            owner.close()
        except BaseException as error:
            errors.append(error)

    worker = threading.Thread(target=close, daemon=True)
    worker.start()
    worker.join(timeout=runtime_timeout("drain"))
    if worker.is_alive():
        raise RuntimeError("Workbench shutdown timed out")
    if errors:
        raise errors[0]


def _socket_path(value):
    path = Path(value)
    parent = path.parent
    info = parent.stat()
    if (
        not path.is_absolute()
        or str(path) != value
        or path.exists()
        or path.is_symlink()
        or parent.resolve(strict=True) != parent
        or parent.is_symlink()
        or not stat.S_ISDIR(info.st_mode)
        or info.st_uid != os.getuid()
        or stat.S_IMODE(info.st_mode) & 0o077
    ):
        raise ValueError("Kernel socket directory is unavailable or unsafe")
    return path


def _error(code, message):
    return JSONResponse({"error": {"code": code, "message": message}})


def _operations(owner):
    return {name: getattr(owner, name) for name in DATABASE_OPERATIONS}


def _admit(value, instance_id, methods, *, authorized=False):
    if not isinstance(value, dict) or set(value) != {
        "operation",
        "args",
        "kwargs",
        "instance_id",
    }:
        raise ValueError("Invalid request envelope")
    operation, args, kwargs = (
        value["operation"],
        value["args"],
        value["kwargs"],
    )
    if (
        not isinstance(operation, str)
        or operation not in methods
        or (operation == "complete_lifecycle" and not authorized)
        or value["instance_id"] != instance_id
        or not isinstance(args, list)
        or not isinstance(kwargs, dict)
    ):
        raise ValueError("Invalid request envelope")
    method = methods[operation]
    try:
        inspect.signature(method).bind(*args, **kwargs)
    except TypeError as error:
        raise ValueError("Invalid request arguments") from error
    return method, args, kwargs


def _health_route(owner, instance_id):
    async def health(_request):
        return JSONResponse(
            {
                "ready": True,
                "instance_id": instance_id,
                "manifest_sha256": owner.selection.manifest_sha256,
                "pid": os.getpid(),
            }
        )

    return Route(HEALTH_PATH, health)


@contextmanager
def _database_connection(owner):
    with owner._interface_lock:
        store = owner._owner()
        with store._lock:
            yield store._connection


class _LifecycleRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    instance_id: str
    name: str
    arguments: dict[str, JsonValue]


def _lifecycle_stream(header, records):
    yield (
        json.dumps({"result": header, "records": records is not None}).encode()
        + b"\n"
    )
    if records is None:
        return
    chunk = bytearray()
    for record in records:
        line = json.dumps(record).encode() + b"\n"
        if chunk and len(chunk) + len(line) > 65536:
            yield bytes(chunk)
            chunk.clear()
        chunk.extend(line)
    yield bytes(chunk) + b"null\n"


def _lifecycle_route(owner, instance_id, authorized):
    async def lifecycle_request(request: Request):
        if not authorized(request):
            return _error("value_error", "Lifecycle grant denied")
        try:
            value = _LifecycleRequest.model_validate(await request.json())
            if value.instance_id != instance_id:
                raise ValueError("Invalid lifecycle Project binding")
            header, records = await anyio.to_thread.run_sync(
                owner.prepare_lifecycle, value.name, value.arguments
            )
        except ValueError as error:
            return _error("value_error", str(error))
        except WorkbenchUnavailableError as error:
            return _error("workbench_unavailable", str(error))

        return StreamingResponse(
            _lifecycle_stream(header, records),
            media_type="application/x-ndjson",
        )

    return Route(LIFECYCLE_REQUEST_PATH, lifecycle_request, methods=["POST"])


def _authorized(write_grant, request):
    expected = f"Bearer {write_grant}".encode()
    headers = request.headers.getlist("authorization")
    return (
        write_grant
        and len(headers) == 1
        and compare_digest(headers[0].encode(), expected)
    )


def create_app(owner, *, write_grant=None):
    methods = _operations(owner)
    instance_id = owner.selection.instance_id

    def database_connection():
        return _database_connection(owner)

    authorized = partial(_authorized, write_grant)

    async def database(request: Request):
        try:
            method, args, kwargs = _admit(
                await request.json(),
                instance_id,
                methods,
                authorized=authorized(request),
            )

            def call():
                if method == methods["status"]:
                    return method(*args, **kwargs)
                with owner._interface_lock:
                    return method(*args, **kwargs)

            with anyio.CancelScope(shield=True):
                result = await anyio.to_thread.run_sync(call)
            return JSONResponse({"result": result})
        except ExplicitBlockingRuntimeFailure as error:
            return _error(error.code, str(error))
        except ValueError as error:
            return _error("value_error", str(error))
        except QueryExecutionError as error:
            return _error("query_error", str(error))
        except WorkbenchUnavailableError:
            return _error(
                "workbench_unavailable",
                "Workbench unavailable; restart required",
            )
        except Exception:
            _LOG.exception("Kernel operation failed")
            return _error("internal", "Kernel operation failed")

    return Starlette(
        routes=[
            _health_route(owner, instance_id),
            Route(DATABASE_PATH, database, methods=["POST"]),
            _lifecycle_route(owner, instance_id, authorized),
            sql_read_route(database_connection, instance_id),
            sql_write_route(database_connection, instance_id, write_grant),
        ]
    )


def _watch_parent(state, stopped):
    while os.read(sys.stdin.fileno(), 4096):
        pass
    stopped.set()
    server = state.get("server")
    if server is not None:
        server.should_exit = True


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--socket", required=True)
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--control-root", required=True)
    parser.add_argument("--instance-id", required=True)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--host-project-root")
    parser.add_argument(
        "--default-workbench-storage", choices=("disk", "memory")
    )
    parser.add_argument(
        "--default-journal-storage", choices=("files", "duckdb")
    )
    parser.add_argument("--model-generation", required=True)
    parser.add_argument("--model-sha256", required=True)
    parser.add_argument("--model-descriptor-sha256", required=True)
    parser.add_argument("--structure-snapshot", required=True)
    args = parser.parse_args(argv)
    write_grant = os.environ.pop("ANECHOIC_KERNEL_WRITE_GRANT", None)
    socket = _socket_path(args.socket)
    stopped = threading.Event()
    state = {}
    watcher = threading.Thread(
        target=_watch_parent, args=(state, stopped), daemon=True
    )
    watcher.start()
    with _owner(args) as owner:
        server = uvicorn.Server(
            uvicorn.Config(
                create_app(owner, write_grant=write_grant),
                uds=str(socket),
                log_level="warning",
                timeout_graceful_shutdown=runtime_timeout("drain"),
            )
        )
        state["server"] = server
        if not stopped.is_set():
            server.run()


if __name__ == "__main__":
    main()
