"""Serve one pinned Project's Workbench through a private Unix socket."""

from __future__ import annotations

import argparse
import asyncio
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager, contextmanager, suppress
import hmac
import logging
import os
from pathlib import Path
from queue import SimpleQueue
import re
import shlex
import signal
import stat
import sys
import threading
import time
from functools import partial

import anyio
from starlette.applications import Starlette
from starlette.datastructures import Headers
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route
import uvicorn

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.\
    native_workflow_definition__pub import declared_release_entrypoint  # fmt: skip
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    SELECTED_LAUNCH_HEADER,
    QueryExecutionError,
    WorkbenchUnavailableError,
)

from ..kernel_client import kernel_client
from ..selected_publication import selected_kernel
from ....backend_tool_api import BackendToolAPI
from ....project_admission import stop_project_admission
from ....workbench_operations import WorkbenchOperations
from ...providers._package__shared import dispatch_lifecycle

_LOG = logging.getLogger(__name__)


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
        raise ValueError("Backend socket directory is unavailable or unsafe")
    return path


def _error(code, message):
    return JSONResponse({"error": {"code": code, "message": message}})


def _operations(owner):
    workbench = WorkbenchOperations(
        query_owner=owner, lock=owner._interface_lock
    )
    return {
        "workbench": workbench.call,
        "lifecycle": partial(dispatch_lifecycle, owner),
        "release_command": partial(_pinned_release_command, owner.selection),
    }


def _release_request(selection, name, arguments):
    from ....project_admission import project_tool_policy

    if name not in ("local_release_command", "public_release_command"):
        raise ValueError("Unknown release command Tool")
    if not project_tool_policy(selection.parameters)[1]:
        raise ValueError("Release workflows are not enabled")
    root = Path(selection.host_root or selection.root)
    if not root.is_absolute():
        raise ValueError("Release command requires an absolute Project root")
    public = name == "public_release_command"
    if not isinstance(arguments, dict) or set(arguments) - (
        {"run_id", "base", "head", "content_draft"} if public else {"run_id"}
    ):
        raise ValueError("Unexpected release command input")
    run_id = arguments.get("run_id")
    pattern = (
        r"[A-Za-z0-9][A-Za-z0-9._:-]*"
        if public
        else r"[A-Za-z0-9][A-Za-z0-9._-]*"
    )
    if not isinstance(run_id, str) or re.fullmatch(pattern, run_id) is None:
        raise ValueError("release-run-id-invalid")
    operation = "public" if public else "local"
    return root, operation, run_id


def _release_command(selection, name, arguments):
    root, operation, run_id = _release_request(selection, name, arguments)
    entrypoint = declared_release_entrypoint(selection, operation)
    args = [
        "uv",
        "run",
        "--project",
        str(root / "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/release"),
        "--locked",
        "--python",
        "3.14",
        "--managed-python",
        "--no-env-file",
        "python",
        "-B",
        "-E",
        str(root / entrypoint),
        operation,
        "--project-root",
        str(root),
        "--run-id",
        run_id,
    ]
    for key in ("base", "head", "content_draft"):
        if key in arguments:
            value = arguments[key]
            if (
                not isinstance(value, str)
                or not value
                or "\0" in value
                or value.startswith("-")
            ):
                raise ValueError(f"{key}-invalid")
            args.extend((f"--{key.replace('_', '-')}", value))
    env = shlex.quote(
        str(root / "LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/.venv-release")
    )
    return {
        "working_directory": str(root),
        "command": f"UV_PROJECT_ENVIRONMENT={env} {shlex.join(args)}",
    }


def _pinned_release_command(binding, name, arguments):
    from ....project_admission import pinned_project

    return _release_command(pinned_project(binding), name, arguments)


def _admit(value, instance_id, methods):
    if not isinstance(value, dict) or set(value) != {
        "operation",
        "name",
        "arguments",
        "instance_id",
        "session_id",
    }:
        raise ValueError("Invalid request envelope")
    operation, name = value["operation"], value["name"]
    session = value["session_id"]
    if (
        not isinstance(operation, str)
        or operation not in methods
        or not isinstance(name, str)
        or value["instance_id"] != instance_id
        or (
            session is not None
            and (not isinstance(session, str) or not session.strip())
        )
    ):
        raise ValueError("Invalid request envelope")
    return methods[operation], name, value["arguments"]


def _worker_runs_route(owner, instance_id):
    async def worker_runs(request: Request):
        if request.query_params.getlist("instance_id") != [instance_id]:
            return _error("value_error", "Invalid Worker Run request binding")
        try:
            result = await anyio.to_thread.run_sync(owner.worker_runs)
        except WorkbenchUnavailableError:
            return _error(
                "workbench_unavailable", "Kernel unavailable; restart required"
            )
        except ValueError, RuntimeError:
            _LOG.exception("Worker Run status request failed")
            return _error("internal", "Worker Run status request failed")
        return JSONResponse({"result": result})

    return Route("/jobs/worker-runs", worker_runs)


class SelectedLaunchLease:
    """Fence a committed selected owner before disposing its dispatch state."""

    def __init__(self, owner):
        self.owner = owner
        self.identity = owner.committed_launch_id
        self._condition = threading.Condition()
        self._accepting = self.identity is not None
        self._in_flight = 0

    def _ready(self):
        return (
            self._accepting
            and self.owner.available
            and self.owner.source_coverage_ready
            and self.owner.committed_launch_id == self.identity
        )

    def ready(self):
        with self._condition:
            return self._ready()

    def acquire(self, identity):
        with self._condition:
            if not self._ready():
                return "workbench_unavailable"
            if identity != [self.identity]:
                return "tool_registry_stale"
            self._in_flight += 1
            return None

    def release(self):
        with self._condition:
            self._in_flight -= 1
            if not self._in_flight:
                self._condition.notify_all()

    def fence(self):
        with self._condition:
            self._accepting = False

    def drain(self):
        with self._condition:
            self._condition.wait_for(lambda: self._in_flight == 0)


class SelectedLaunchGate:
    def __init__(self, app, lease):
        self.app = app
        self.lease = lease

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["path"] == "/health":
            await self.app(scope, receive, send)
            return
        identity = (
            Headers(scope=scope).getlist(SELECTED_LAUNCH_HEADER)
            if scope["path"] in {"/", "/workbench"}
            else [self.lease.identity]
        )
        error = self.lease.acquire(identity)
        if error is not None:
            message = (
                "Selected launch changed"
                if error == "tool_registry_stale"
                else "Selected launch unavailable"
            )
            await _error(error, message)(scope, receive, send)
            return
        try:
            await self.app(scope, receive, send)
        finally:
            self.lease.release()


def _health_route(owner, instance_id, selected_lease=None, current_stop=None):
    async def health(_request):
        ready = (
            selected_lease.ready()
            if selected_lease is not None
            else owner.available
            and (current_stop is None or not current_stop.stopped.is_set())
        )
        ready = ready and owner.source_coverage_ready
        return JSONResponse(
            {
                "ready": ready,
                "instance_id": instance_id,
                "manifest_sha256": owner.selection.manifest_sha256,
                "pid": os.getpid(),
                "kernel_pid": owner.pid,
                **(
                    {"selected_launch_id": selected_lease.identity}
                    if selected_lease is not None
                    else {}
                ),
            },
            status_code=200 if ready else 503,
        )

    return Route("/health", health)


def _tool_context_route(owner, instance_id):
    async def context(request):
        token = os.environ.get("ANECHOIC_TOOL_CONTEXT_TOKEN")
        supplied = request.headers.getlist("X-Anechoic-Tool-Context-Token")
        if (
            not token
            or len(supplied) != 1
            or not hmac.compare_digest(token.encode(), supplied[0].encode())
        ):
            return _error("tool_unavailable", "Unknown Tool")
        if list(request.query_params.multi_items()) != [
            ("instance_id", instance_id)
        ]:
            return _error("value_error", "Invalid Tool request binding")
        if (
            getattr(owner, "typed_publication", False) is True
            or not owner.available
            or owner.database_socket is None
        ):
            return _error(
                "workbench_unavailable", "Project catalog unavailable"
            )
        from ....project_admission import pinned_project

        try:
            selection = pinned_project(owner.selection)
        except ValueError:
            return _error("tool_registry_stale", "Project binding changed")
        return JSONResponse(
            {
                "result": {
                    "instance_id": instance_id,
                    "database_socket": str(owner.database_socket),
                    "binding": {
                        "root": str(selection.root),
                        "control_root": str(selection.control_root),
                        "manifest_path": str(selection.manifest_path),
                        "project_prefix": selection.project_prefix,
                        "manifest_sha256": selection.manifest_sha256,
                    },
                }
            }
        )

    return Route("/tool-context", context)


def _workbench_route(methods, instance_id):
    async def workbench(request: Request):
        try:
            method, name, arguments = _admit(
                await request.json(), instance_id, methods
            )
            with anyio.CancelScope(shield=True):
                result = await anyio.to_thread.run_sync(
                    method, name, arguments
                )
            return JSONResponse({"result": result})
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
            _LOG.exception("Backend operation failed")
            return _error("internal", "Backend operation failed")

    return Route("/workbench", workbench, methods=["POST"])


def create_app(owner, *, selected_lease=None, current_stop=None):
    if getattr(owner, "typed_publication", False) is True:
        selected_lease = selected_lease or SelectedLaunchLease(owner)
        if selected_lease.owner is not owner:
            raise ValueError(
                "Selected launch lease belongs to a different owner"
            )
    methods = _operations(owner)
    tools = BackendToolAPI(owner, methods)
    instance_id = owner.selection.instance_id

    @asynccontextmanager
    async def lifespan(_app):
        try:
            yield
        finally:
            if selected_lease is not None:
                selected_lease.fence()
                await anyio.to_thread.run_sync(selected_lease.drain)
            await tools.close()

    app = Starlette(
        lifespan=lifespan,
        routes=[
            _health_route(owner, instance_id, selected_lease, current_stop),
            _tool_context_route(owner, instance_id),
            _workbench_route(methods, instance_id),
            _worker_runs_route(owner, instance_id),
            Route("/", tools.catalog),
            Route("/", tools.invoke, methods=["POST"]),
        ],
    )
    if selected_lease is not None:
        app.add_middleware(SelectedLaunchGate, lease=selected_lease)
    elif current_stop is not None:
        app.add_middleware(
            _CurrentStopGate, owner_stop=current_stop, owner=owner
        )
    return app


class SelectedLaunch:
    def __init__(self, continuation=None):
        self.continuation = continuation
        self.stopped = threading.Event()
        self.process = None
        self.drift = threading.Event()
        self._stopping = False
        self._lock = threading.Lock()
        self._source_stop = None
        self._stop_started_ns = None
        self._signal_sent_ns = None
        self.lease = None
        self.owner = None
        self.kernel = None
        self.app = None
        self.lifespan = None

    def catalog_drift(self):
        with self._lock:
            self.drift.set()
            if self.lease is not None:
                self.lease.fence()

    def attach(self, lease):
        with self._lock:
            if self.drift.is_set() or self._stopping:
                lease.fence()
            self.lease = lease

    def bind_process(self, process):
        with self._lock:
            self.process = process
            if self._stopping:
                self._terminate()

    def bind_source_stop(self, event):
        with self._lock:
            self._source_stop = event
            if self._stopping:
                event.set()

    def stop(self):
        with self._lock:
            if self._stopping:
                return
            self._stopping = True
            self.stopped.set()
            self._stop_started_ns = time.monotonic_ns()
            if self._source_stop is not None:
                self._source_stop.set()
            if self.lease is not None:
                self.lease.fence()
            self._terminate()

    def _terminate(self):
        process = self.process
        if process is not None and process.poll() is None:
            with suppress(ProcessLookupError):
                process.terminate()
                self._signal_sent_ns = time.monotonic_ns()

    def stop_evidence(self):
        with self._lock:
            return {
                "stop_started_ns": self._stop_started_ns,
                "signal_sent_ns": self._signal_sent_ns,
                "kernel_pid": self.process.pid if self.process else None,
            }

    def disposed(self):
        return self.process is None or self.process.poll() is not None


class SelectedBackend:
    """Keep the private Backend and socket while replacing its selected owner."""

    def __init__(self, args, stopped):
        self._args = args
        self._root = Path(args.project_root)
        self._root_identity = self._project_identity()
        self._stopped = stopped
        self._worker = ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="selected-owner"
        )
        self._active = None
        self._launch = None
        self._history_owner = None
        self._app = Starlette(lifespan=self._lifespan)

    def stop(self):
        """Fence a launch that exists now or binds after this stop.

        _install publishes the launch before checking this stop latch.
        SelectedLaunch fences leases and binds late children under its lock.
        """
        self._stopped.set()
        launch = self._launch
        if launch is not None:
            launch.stop()

    def _project_identity(self):
        if self._root.resolve(strict=True) != self._root:
            raise WorkbenchUnavailableError("Selected Project root changed")
        info = self._root.stat()
        return info.st_dev, info.st_ino

    async def _work(self, work, *args):
        operation = asyncio.get_running_loop().run_in_executor(
            self._worker, partial(work, *args)
        )
        try:
            return await asyncio.shield(operation)
        except asyncio.CancelledError:
            await asyncio.gather(operation, return_exceptions=True)
            raise

    def _enter(self, args, launch):
        if self._project_identity() != self._root_identity:
            raise WorkbenchUnavailableError("Selected Project root changed")
        kernel = kernel_client(args, selected_launch=launch)
        owner = kernel.__enter__()
        launch.kernel, launch.owner = kernel, owner

    async def _install(self, args, launch):
        self._launch = launch
        try:
            if self._stopped.is_set():
                raise WorkbenchUnavailableError("Selected launch stopped")
            await self._work(self._enter, args, launch)
            self._history_owner = launch.owner
            launch.attach(SelectedLaunchLease(launch.owner))
            if (
                not launch.lease.ready()
                or self._project_identity() != self._root_identity
            ):
                raise WorkbenchUnavailableError(
                    "Selected startup binding changed"
                )
            launch.app = create_app(launch.owner, selected_lease=launch.lease)
            lifespan = launch.app.router.lifespan_context(launch.app)
            await lifespan.__aenter__()
            launch.lifespan = lifespan
            if self._stopped.is_set() or not launch.lease.ready():
                raise WorkbenchUnavailableError(
                    "Selected launch was fenced before install"
                )
            launch.continuation = None
            self._active = launch
        except BaseException:
            await self._dispose(launch)
            raise

    async def _dispose(self, launch):
        if self._active is launch:
            self._active = None
        try:
            if launch.lease is not None:
                launch.lease.fence()
                await self._work(launch.lease.drain)
            if launch.lifespan is not None:
                await launch.lifespan.__aexit__(None, None, None)
                launch.lifespan = None
        finally:
            if launch.kernel is not None:
                kernel, launch.kernel = launch.kernel, None
                await self._work(kernel.__exit__, None, None, None)
        if not launch.disposed():
            raise WorkbenchUnavailableError(
                "Selected child disposal is unconfirmed"
            )
        if self._launch is launch:
            self._launch = None

    async def _close_authority(self):
        if self._history_owner is not None:
            owner, self._history_owner = self._history_owner, None
            await self._work(owner.close_selected_continuity)

    async def _replace(self, old):
        old.lease.fence()
        try:
            await self._work(old.lease.drain)
            if self._stopped.is_set():
                return
            selection = await self._work(old.owner.selected_replacement)
        finally:
            await self._dispose(old)
        if self._stopped.is_set():
            return
        continuation = await self._work(
            old.owner.selected_continuation, selection, self._root_identity
        )
        args = argparse.Namespace(**vars(self._args))
        args.manifest_sha256 = selection.manifest_sha256
        if not self._stopped.is_set():
            await self._install(args, SelectedLaunch(continuation))

    async def _monitor(self):
        try:
            while not self._stopped.is_set() and self._active is not None:
                launch = self._active
                if not launch.owner.available:
                    await self._dispose(launch)
                    await self._close_authority()
                    return
                elif not launch.owner.source_coverage_ready:
                    await asyncio.sleep(0.1)
                elif launch.drift.is_set():
                    await self._replace(launch)
                else:
                    await asyncio.sleep(0.1)
        except Exception as error:
            _LOG.warning(
                "Selected Project owner fenced: %s", type(error).__name__
            )
            if self._active is not None:
                await self._dispose(self._active)
            await self._close_authority()

    @asynccontextmanager
    async def _lifespan(self, _app):
        try:
            await self._install(self._args, SelectedLaunch())
            monitor = asyncio.create_task(self._monitor())
            try:
                yield
            finally:
                self.stop()
                await monitor
        finally:
            try:
                try:
                    if self._active is not None:
                        await self._dispose(self._active)
                finally:
                    await self._close_authority()
            finally:
                self._worker.shutdown()

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self._app(scope, receive, send)
        elif self._active is not None:
            await self._active.app(scope, receive, send)
        else:
            response = (
                JSONResponse({"ready": False}, status_code=503)
                if scope["path"] == "/health"
                else _error(
                    "workbench_unavailable", "Selected launch unavailable"
                )
            )
            await response(scope, receive, send)


class _CurrentOwnerStop:
    """Fence a single Current launch and act on its exact owned child."""

    def __init__(self, stopped):
        self.stopped = stopped
        self._lock = threading.Lock()
        self._orchestrator = None
        self._process = None
        self._signalled = False
        self._source_stop = None

    def bind_source_stop(self, event):
        with self._lock:
            self._source_stop = event
            if self.stopped.is_set():
                event.set()

    def bind_orchestrator(self, orchestrator):
        with self._lock:
            if self.stopped.is_set():
                raise WorkbenchUnavailableError("Current launch stopped")
            self._orchestrator = orchestrator

    def bind_process(self, process):
        with self._lock:
            self._process = process
            if self.stopped.is_set():
                self._kill_child()
                raise WorkbenchUnavailableError("Current launch stopped")

    def stop(self):
        with self._lock:
            self.stopped.set()
            if self._source_stop is not None:
                self._source_stop.set()
            if self._signalled:
                return
            self._kill_child()
            self._signalled = True
            orchestrator = self._orchestrator
        if orchestrator is not None:
            orchestrator.request_stop()

    def _kill_child(self):
        process = self._process
        if process is not None and process.poll() is None:
            with suppress(ProcessLookupError):
                process.kill()


class _CurrentStopGate:
    def __init__(self, app, owner_stop, owner):
        self._app = app
        self._stopped = owner_stop.stopped
        self._owner = owner

    async def __call__(self, scope, receive, send):
        if (
            scope["type"] != "http"
            or scope["path"] == "/health"
            or (
                not self._stopped.is_set()
                and self._owner.source_coverage_ready
            )
        ):
            await self._app(scope, receive, send)
            return
        reason = (
            "Current launch stopped"
            if self._stopped.is_set()
            else "Current source coverage unavailable"
        )
        await _error("workbench_unavailable", reason)(scope, receive, send)


class _OwnerServer(uvicorn.Server):
    def __init__(self, config, *, request_stop):
        super().__init__(config)
        self._request_stop = request_stop

    def handle_exit(self, sig, frame):
        loop = asyncio.get_running_loop()
        handle_exit = super().handle_exit

        def drain():
            with suppress(RuntimeError):
                loop.call_soon_threadsafe(handle_exit, sig, frame)

        self._request_stop(drain)


@contextmanager
def _startup_signals(stop):
    pending = SimpleQueue()

    def request_stop(after=None):
        pending.put(partial(stop_then, after))

    def enqueue(_sig, _frame):
        request_stop()

    def stop_then(after):
        try:
            stop()
        except OSError, RuntimeError:
            _LOG.exception("Explicit Backend owner stop failed")
        finally:
            if after is not None:
                after()

    def dispatch():
        while (action := pending.get()) is not None:
            action()

    relay = threading.Thread(target=dispatch, name="backend-owner-signals")
    relay.start()
    prior = {}
    try:
        for signum in (signal.SIGTERM, signal.SIGINT):
            prior[signum] = signal.signal(signum, enqueue)
        yield request_stop
    finally:
        for signum, handler in prior.items():
            signal.signal(signum, handler)
        pending.put(None)
        relay.join()


def _stop_launch(state, stopped):
    stopped.set()
    try:
        current_stop = state.get("current_stop")
        if current_stop is not None:
            current_stop.stop()
        stop_selected = state.get("stop_selected")
        if stop_selected is not None:
            stop_selected()
    finally:
        stop_project_admission()


def _watch_parent(state, stop):
    while os.read(sys.stdin.fileno(), 4096):
        pass
    try:
        stop()
    finally:
        server = state.get("server")
        if server is not None:
            server.should_exit = True


@contextmanager
def _launch_stop(state, stopped):
    stop = partial(_stop_launch, state, stopped)
    with _startup_signals(stop) as request_stop:
        threading.Thread(
            target=_watch_parent, args=(state, stop), daemon=True
        ).start()
        yield request_stop


def _watch_kernel(owner, server):
    owner.wait()
    server.should_exit = True


def _parse_args(argv):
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
    return parser.parse_args(argv)


def main(argv=None):
    args = _parse_args(argv)
    socket = _socket_path(args.socket)
    stopped = threading.Event()
    selected = selected_kernel() == "C115"
    current_stop = None if selected else _CurrentOwnerStop(stopped)
    state = {"current_stop": current_stop}
    with _launch_stop(state, stopped) as request_stop:
        if selected:
            _serve_selected(args, socket, stopped, state, request_stop)
        else:
            _serve_current(args, socket, current_stop, state, request_stop)


def _serve_selected(args, socket, stopped, state, request_stop):
    backend = SelectedBackend(args, stopped)
    state["stop_selected"] = backend.stop
    server = _OwnerServer(
        uvicorn.Config(backend, uds=str(socket), log_level="warning"),
        request_stop=request_stop,
    )
    state["server"] = server
    if not stopped.is_set():
        server.run()
        if server.lifespan.error_occurred or server.lifespan.shutdown_failed:
            raise RuntimeError("Selected owner shutdown is unconfirmed")


def _serve_current(args, socket, current_stop, state, request_stop):
    with kernel_client(args, current_stop=current_stop) as owner:
        server = _OwnerServer(
            uvicorn.Config(
                create_app(owner, current_stop=current_stop),
                uds=str(socket),
                log_level="warning",
            ),
            request_stop=request_stop,
        )
        state["server"] = server
        threading.Thread(
            target=_watch_kernel, args=(owner, server), daemon=True
        ).start()
        if not current_stop.stopped.is_set() and owner.available:
            server.run()


if __name__ == "__main__":
    main()
