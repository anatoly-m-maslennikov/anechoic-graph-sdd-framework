"""Serve one pinned Project's Kernel through a private Unix socket."""

from __future__ import annotations

import argparse
import inspect
import json
import logging
import os
import stat
import sys
import threading
from contextlib import contextmanager
from functools import partial
from pathlib import Path
from secrets import compare_digest

import anyio
import uvicorn
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.project_session import (
    ProjectConnection,
    ProjectSessionGrant,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.project_database__pub import (
    live_project_database,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.manifest_pin__pub import (
    NativeManifestChanged,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.structure.structure__shared import (
    read_structure,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    DATABASE_OPERATIONS,
    DATABASE_PATH,
    HEALTH_PATH,
    LIFECYCLE_REQUEST_PATH,
    PROJECT_SELECTION,
    SOURCE_EVENTS,
    AtomBasisRequest,
    GraphBasisRequest,
    KernelBinding,
    QueryExecutionError,
    StaleProjectionBasis,
    WorkbenchUnavailableError,
)
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    ExplicitBlockingRuntimeFailure,
)
from pydantic import BaseModel, ConfigDict, JsonValue
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, StreamingResponse
from starlette.routing import Route

from .atom_publication import (
    atom_publication_route,
    formal_publication_route,
    graph_publication_route,
    rebuild_publication_route,
    startup_publication_route,
)
from .kernel_query.query_database.query_database__shared import (
    sql_read_route,
    sql_write_route,
)
from .native_query_runtime import NativeQueryInputs
from .native_service_owner import NativeQueryOwner

_LOG = logging.getLogger(__name__)


def _inputs(binding):
    extensions = os.environ.get("ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY")
    return NativeQueryInputs(
        None,
        binding.relation_types,
        binding.inverses,
        extension_directory=Path(extensions) if extensions else None,
        require_atom_state=binding.requires_atom_state,
        require_atom_header=binding.requires_atom_header,
        ticket_labels=binding.ticket_labels,
        require_manifest_summary=binding.requires_manifest_summary,
        status_domains=binding.status_domains,
        model_generation=binding.model_pin,
        realization_options=binding.realization_options,
        watcher_owner_epoch=getattr(binding, "watcher_owner_epoch", None),
    )


def _admit_kernel_binding(args, binding):
    generation = Path(args.model_generation)
    snapshot = Path(args.structure_snapshot)
    selection = binding.selection
    expected_parent = (
        Path(args.project_root) / ".anechoic_tmp/manifest_runtime"
    )
    if (
        not generation.is_absolute()
        or generation.resolve(strict=True) != generation
        or generation.parent != expected_parent
        or snapshot != generation / "structure.json"
        or snapshot.resolve(strict=True) != snapshot
        or selection.structure_snapshot != snapshot
        or binding.model_pin
        != (
            args.model_generation,
            args.model_sha256,
            args.model_descriptor_sha256,
        )
    ):
        raise ValueError("Invalid Model generation binding")
    structure = read_structure(snapshot)
    if (
        str(selection.root) != args.project_root
        or str(selection.control_relative) != args.control_root
        or selection.instance_id != args.instance_id
        or selection.manifest_sha256 != args.manifest_sha256
        or structure.model_sha256 != args.model_sha256
        or structure.project["sha256"] != selection.manifest_sha256
        or structure.project["ref"] != selection.manifest_ref
    ):
        raise ValueError("Project or Model binding changed")
    return selection


@contextmanager
def _owner(args, binding):
    selection = _admit_kernel_binding(args, binding)
    generation = getattr(args, "generation_database", None)
    options = {} if generation is None else {"generation_database": generation}
    handoff = getattr(args, "live_project_session", None)
    if handoff is not None:
        grant = ProjectSessionGrant.parse(handoff, selection.instance_id)
        database = live_project_database(selection.root)
        if generation is not None or grant.database_path != database:
            raise ValueError("Live Project database binding differs")
        options["live_database"] = (
            database,
            partial(
                ProjectConnection,
                grant.socket_path,
                grant.instance_id,
                credential=grant,
            ),
        )
    owner = NativeQueryOwner(selection, _inputs(binding), **options)
    try:
        owner.prepare_database()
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
    worker.join()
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


def _source_events(value):
    return SOURCE_EVENTS.dump_python(SOURCE_EVENTS.validate_python(value))


_SOURCE_ARGUMENTS = {
    "source_events": _source_events,
    "watcher_batch_admit": None,
    "watcher_batch_publish": None,
    "watcher_batch_ack": None,
    "graph_basis": lambda data: GraphBasisRequest.model_validate(
        {"events": data} if isinstance(data, list) else data
    ),
    "complete_lifecycle": None,
    "atom_basis": lambda data: AtomBasisRequest.model_validate_json(
        json.dumps(data)
    ),
}
_PRIVATE_OPERATIONS = frozenset(_SOURCE_ARGUMENTS) | {
    "begin_analysis_batch",
    "complete_analysis_batch",
    "rebuild_basis",
    "startup_graph_basis",
    "snapshot_generation",
    "prepare_generation_saved_query",
    "save_generation_query",
    "prepare_generation_view_run",
    "finish_generation_view_run",
    "prepare_generation_view_fetch",
    "prepare_generation_view_check",
    "remove_generation_view",
}


def _operations(owner):
    methods = {name: getattr(owner, name) for name in DATABASE_OPERATIONS}
    for name in (
        "begin_analysis_batch",
        "complete_analysis_batch",
        "watcher_batch_admit",
        "watcher_batch_publish",
        "watcher_batch_ack",
    ):
        if hasattr(owner, name):
            methods[name] = getattr(owner, name)
    if getattr(owner, "_generation_database", None) is not None:
        methods["snapshot_generation"] = owner.snapshot_generation
        methods["prepare_generation_saved_query"] = (
            owner.prepare_generation_saved_query
        )
        methods["save_generation_query"] = owner.save_generation_query
        methods["prepare_generation_view_run"] = (
            owner.prepare_generation_view_run
        )
        methods["finish_generation_view_run"] = (
            owner.finish_generation_view_run
        )
        methods["prepare_generation_view_fetch"] = (
            owner.prepare_generation_view_fetch
        )
        methods["prepare_generation_view_check"] = (
            owner.prepare_generation_view_check
        )
        methods["remove_generation_view"] = owner.remove_generation_view
    methods["complete_lifecycle"] = partial(
        owner.complete_lifecycle, forwarded=True
    )
    return methods


def _request_arguments(operation, args, kwargs):
    if operation in _SOURCE_ARGUMENTS:
        if len(args) != 1 or kwargs:
            raise ValueError("Invalid source request arguments")
        parse = _SOURCE_ARGUMENTS[operation]
        if parse is not None:
            args = [parse(args[0])]
        if (
            operation == "watcher_batch_admit"
            and isinstance(args[0], dict)
            and set(args[0]) == {"receipt", "selection", "model_pin"}
        ):
            args = [
                args[0]
                | {
                    "selection": PROJECT_SELECTION.validate_json(
                        json.dumps(args[0]["selection"])
                    )
                }
            ]
    if operation == "rebuild_basis" and "selection" in kwargs:
        kwargs = kwargs | {
            "selection": PROJECT_SELECTION.validate_json(
                json.dumps(kwargs["selection"])
            )
        }
    return args, kwargs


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
        or (operation in _PRIVATE_OPERATIONS and not authorized)
        or value["instance_id"] != instance_id
        or not isinstance(args, list)
        or not isinstance(kwargs, dict)
    ):
        raise ValueError("Invalid request envelope")
    method = methods[operation]
    args, kwargs = _request_arguments(operation, args, kwargs)
    try:
        inspect.signature(method).bind(*args, **kwargs)
    except TypeError as error:
        raise ValueError("Invalid request arguments") from error
    return method, args, kwargs


def _health_route(owner, instance_id):
    async def health(_request):
        return JSONResponse(
            {
                "ready": owner._startup_complete,
                "instance_id": instance_id,
                "manifest_sha256": owner.selection.manifest_sha256,
                "pid": os.getpid(),
            }
        )

    return Route(HEALTH_PATH, health)


@contextmanager
def _database_connection(owner):
    with owner._interface_lock:
        store = owner._store
        if store is None or not store._available:
            raise WorkbenchUnavailableError("Project database unavailable")
        with store._lock:
            yield store._connection


@contextmanager
def _database_reader(owner):
    """Lease an admitted Project connection for one read-only request."""
    store = owner._store
    if store is None or not store._available or store._result_sessions is None:
        raise WorkbenchUnavailableError("Project database unavailable")
    with store._result_sessions.lease(store) as session:
        yield session._connection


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


def _call_operation(owner, methods, method, args, kwargs):
    if (
        method == methods["status"]
        or method == methods.get("begin_analysis_batch")
        or (method == methods["run"] and not kwargs.get("save"))
    ):
        return method(*args, **kwargs)
    with owner._interface_lock:
        store = owner._store
        if (
            store is not None
            and store._result_sessions is not None
            and method
            in (
                methods["run"],
                methods["page"],
                methods["interface_call"],
            )
        ):
            with store._lock, store._result_sessions.exclusive():
                return method(*args, **kwargs)
        return method(*args, **kwargs)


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

            with anyio.CancelScope(shield=True):
                result = await anyio.to_thread.run_sync(
                    _call_operation, owner, methods, method, args, kwargs
                )
            return JSONResponse({"result": result})
        except ExplicitBlockingRuntimeFailure as error:
            return _error(error.code, str(error))
        except ValueError as error:
            code = {
                NativeManifestChanged: "manifest_changed",
                StaleProjectionBasis: "stale_projection_basis",
            }.get(type(error), "value_error")
            return _error(code, str(error))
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
            startup_publication_route(owner, database_connection, authorized),
            atom_publication_route(owner, database_connection, authorized),
            graph_publication_route(owner, database_connection, authorized),
            rebuild_publication_route(owner, database_connection, authorized),
            formal_publication_route(
                owner, database_connection, authorized, _inputs
            ),
            sql_read_route(partial(_database_reader, owner), instance_id),
            sql_write_route(database_connection, instance_id, write_grant),
        ]
    )


def _watch_parent(server):
    while os.read(sys.stdin.fileno(), 4096):
        pass
    server.should_exit = True


def _probe_formal_binding(root, instance_id):
    import duckdb

    path = Path(root) / ".anechoic_runtime/db/project.duckdb"
    if not path.exists():
        return None
    for source in (path, path.with_name(path.name + ".wal")):
        if source.resolve() != source:
            raise ValueError("Unsafe Project database path")
        if source.exists():
            info = source.stat()
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError("Unsafe Project database path")
    with duckdb.connect(
        str(path), read_only=True, config={"threads": 1}
    ) as reader:
        if not reader.execute("""
            SELECT 1 FROM duckdb_tables()
            WHERE database_name = current_database() AND schema_name = 'ops'
              AND table_name = 'formal_bootstrap_binding'
        """).fetchone():
            return None
        row = reader.execute(
            """
            SELECT b.selection, a.id, a.model, a.structure
            FROM ops.formal_bootstrap_binding b
            JOIN ontology.applicable_model a USING (instance_id)
            WHERE b.instance_id = ?
        """,
            [instance_id],
        ).fetchone()
    if row is None:
        return None
    selection, generation, model, structure = row
    return {
        "selection": json.loads(selection),
        "generation": generation,
        "model": json.loads(model),
        "structure": structure,
    }


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) == 3 and argv[0] == "--probe-formal-binding":
        print(json.dumps(_probe_formal_binding(*argv[1:])))
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--socket", required=True)
    parser.add_argument("--generation-database")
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
    args.live_project_session = os.environ.pop("ANECHOIC_C115_PROJECT_SESSION", None)
    socket = _socket_path(args.socket)
    if args.generation_database is not None:
        generation = Path(args.generation_database)
        if (
            not generation.is_absolute()
            or str(generation) != args.generation_database
            or generation.parent != socket.parent
            or generation == socket
            or generation.exists()
            or generation.is_symlink()
        ):
            raise ValueError("Invalid private generation database path")
        args.generation_database = generation
    binding = KernelBinding.model_validate_json(sys.stdin.buffer.readline())
    with _owner(args, binding) as owner:
        server = uvicorn.Server(
            uvicorn.Config(
                create_app(owner, write_grant=write_grant),
                uds=str(socket),
                log_level="warning",
            )
        )
        threading.Thread(
            target=_watch_parent, args=(server,), daemon=True
        ).start()
        server.run()


if __name__ == "__main__":
    main()
