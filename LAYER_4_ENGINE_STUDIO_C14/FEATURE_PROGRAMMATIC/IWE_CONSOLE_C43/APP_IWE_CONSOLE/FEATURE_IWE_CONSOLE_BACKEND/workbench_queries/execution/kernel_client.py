"""Call the Kernel that owns the selected Project's database."""

import json
import logging
import os
import subprocess
import sys
import threading
from contextlib import ExitStack, closing, contextmanager
from dataclasses import replace
from functools import partial
from pathlib import Path, PurePosixPath
from secrets import token_urlsafe
from socket import socketpair
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from uuid import uuid4

import httpx2
from FEATURE_PROGRAMMATIC.DATABASE_READ_WRITE.kernel_write__pub import (
    KernelWrite,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.journal.journal__shared import (
    journal_storage,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.manifest_pin__pub import (
    NativeManifestChanged,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    realization_options,
    select_project,
    with_storage_defaults,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_basis__pub import (
    capture_request,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.watch.watch__shared import (
    changed_project_directories,
    watch_project,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.PROJECT_SUPPORT.RUNTIME_SUPPORT.RUNTIME_SUPPORT__shared import (
    make_unbound_technical_logger,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.MANIFEST_RUNTIME_C62.MANIFEST_RUNTIME_C62__shared import (
    run_manifest_runtime,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.MANIFEST_RUNTIME_C62.model_host_CS2.model_host_CS2__shared import (
    reviewed_native_model,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.ORCHESTRATOR_C66.ORCHESTRATOR_C66__shared import (
    Orchestrator,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.capture_staging__shared import (
    discard_capture,
    prepare_capture_staging,
    seal_capture,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    ATOM_PUBLICATION_PATH,
    DATABASE_OPERATIONS,
    DATABASE_PATH,
    GRAPH_PUBLICATION_PATH,
    GraphPublication,
    HEALTH_PATH,
    KERNEL_PROCESS_MODULE,
    LIFECYCLE_REQUEST_PATH,
    PROJECT_SELECTION,
    REBUILD_PUBLICATION_PATH,
    STARTUP_PUBLICATION_PATH,
    AtomBasisRequest,
    AtomPublication,
    KernelBinding,
    QueryExecutionError,
    RebuildPublication,
    StaleProjectionBasis,
    StartupPublication,
    WorkbenchUnavailableError,
)
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    ExplicitBlockingRuntimeFailure,
)
from runtime_settings_CS7.runtime_settings_CS7__public import (
    runtime_timeout,
)

from .lifecycle_publication import complete_lifecycle
from .project_events import (
    _send_events,
    manifest_updated,
    relay_source_events,
    resolve_changed_project,
)
from .rust_events import RustEvents, relay_rust_events
from .source_dispatch import SourceProviders

_LOG = logging.getLogger(__name__)
_OPERATIONS = frozenset(DATABASE_OPERATIONS) - {
    "atom_basis",
    "graph_basis",
    "rebuild_basis",
    "status",
    "source_events",
}


@contextmanager
def _startup_phase(operation, *, enabled=True):
    logger = None
    if enabled and sys.stderr is not None:
        try:
            logger, _ = make_unbound_technical_logger(component="C43")
        except Exception:
            pass
    if logger is None:
        yield
        return
    fields = {
        "operation": operation,
        "code": operation,
        "relative_path": "",
        "reason": "",
    }
    started = monotonic()
    logger.emit(
        severity="INFO",
        event=operation + "_started",
        outcome="started",
        **fields,
    )
    try:
        yield
    except BaseException:
        logger.emit(
            severity="ERROR",
            event=operation + "_failed",
            outcome="failed",
            elapsed_ms=(monotonic() - started) * 1000,
            **fields,
        )
        raise
    else:
        logger.emit(
            severity="INFO",
            event=operation + "_completed",
            outcome="succeeded",
            elapsed_ms=(monotonic() - started) * 1000,
            **fields,
        )


class KernelClient:
    def __init__(
        self,
        selection,
        process,
        http,
        database_socket,
        sql_writer,
        orchestrator,
        snapshot,
        source,
    ):
        self.selection = selection
        self._process, self._bootstrap = process
        self._http = http
        self._source = source
        self.database_socket = database_socket
        self.sql_writer = sql_writer
        self._orchestrator = orchestrator
        self.lifecycle_snapshot = snapshot
        self._interface_lock = threading.RLock()
        self._pending_atom_events = {}
        self._archive_complete = False

    @property
    def available(self):
        return self._process.poll() is None

    @property
    def pid(self):
        return self._process.pid

    def start(self, binding: KernelBinding, model):
        self._admitted = binding.selection
        self._model_pin = binding.model_pin
        self._current_selection = None
        self._model = model
        with _startup_phase("startup_kernel_open"):
            self._bootstrap.sendall(binding.model_dump_json().encode() + b"\n")
            self._await_kernel(ready=False)
        with _startup_phase("startup_capture_basis"):
            prepare_capture_staging(self.sql_writer)
            capture = capture_request(
                binding.selection, binding.status_domains
            )
            basis = self.write_request("startup_graph_basis")
        if basis["defer_archives"]:
            capture["defer_archives"] = []
        submission = StartupPublication(
            instance_id=self.selection.instance_id,
            model_pin=self._model_pin,
        )
        result = self._publish_capture(
            STARTUP_PUBLICATION_PATH,
            submission,
            capture=capture,
            graph=basis["graph"],
            graph_after_atoms=True,
        )
        if result != {"accepted": True}:
            raise WorkbenchUnavailableError("Startup facts were not published")
        with _startup_phase("startup_kernel_ready"):
            self._await_kernel(ready=True)

    def _await_kernel(self, *, ready):
        expected = {
            "ready": ready,
            "instance_id": self.selection.instance_id,
            "manifest_sha256": self.selection.manifest_sha256,
            "pid": self._process.pid,
        }
        while self.available:
            try:
                response = self._http.get(
                    HEALTH_PATH, timeout=runtime_timeout("probe")
                )
            except httpx2.TransportError:
                sleep(0.05)
                continue
            if response.status_code != 200 or response.json() != expected:
                raise RuntimeError(
                    "Kernel reported a different Project binding"
                )
            return
        raise WorkbenchUnavailableError(
            "Kernel did not start; see process diagnostics"
        )

    def __getattr__(self, name):
        if name not in _OPERATIONS:
            raise AttributeError(name)
        return partial(self._request, name)

    def _request(self, operation, *args, **kwargs):
        return self._call(
            "POST",
            DATABASE_PATH,
            json={
                "operation": operation,
                "args": args,
                "kwargs": kwargs,
                "instance_id": self.selection.instance_id,
            },
        )

    def _lifecycle_headers(self):
        return {"Authorization": f"Bearer {self.sql_writer.write_grant}"}

    @contextmanager
    def lifecycle_request(self, name, arguments):
        with self._http.stream(
            "POST",
            LIFECYCLE_REQUEST_PATH,
            json={
                "instance_id": self.selection.instance_id,
                "name": name,
                "arguments": arguments,
            },
            headers=self._lifecycle_headers(),
        ) as response:
            response.raise_for_status()
            lines = iter(response.iter_lines())
            header = json.loads(next(lines, "null"))
            if not isinstance(header, dict) or "result" not in header:
                fault = (
                    header.get("error", {}) if isinstance(header, dict) else {}
                )
                raise WorkbenchUnavailableError(
                    fault.get("message", "Lifecycle request unavailable")
                )
            yield (
                header["result"],
                _lifecycle_records(lines) if header["records"] else None,
            )

    def complete_lifecycle(self, outcome):
        return complete_lifecycle(self, outcome)

    def source_events(self, batch, *, atom_source=False, reconcile=False):
        with self._interface_lock:
            if atom_source:
                if reconcile:
                    self._reconcile_atom_events(batch)
                elif batch:
                    self._apply_atom_events(batch, retry=True)
                self.complete_startup_archive()
                return
            if batch:
                control = PurePosixPath(self._admitted.control_relative)
                external = [
                    event
                    for event in batch
                    if any(
                        raw and not PurePosixPath(raw).is_relative_to(control)
                        for raw in (
                            event.get("old_path"),
                            event.get("new_path"),
                        )
                    )
                ]
                if external:
                    self._apply_atom_events(external)
                self.complete_startup_archive()
                self._publish_watched_graph(batch)
            return self.write_request("source_events", batch)

    def _reconcile_atom_events(self, batch):
        self._pending_atom_events.update(
            {
                (row["operation"], row["old_path"], row["new_path"]): row
                for row in batch
            }
        )
        pending = list(self._pending_atom_events.values())
        try:
            if manifest_updated(
                self._current_selection or self._admitted, pending
            ):
                self._refresh_manifest()
            try:
                self._publish_watched_atoms(pending, full=True)
            except NativeManifestChanged:
                self._refresh_manifest()
                self._publish_watched_atoms(pending, full=True)
        except WorkbenchUnavailableError:
            raise
        except (ValueError, RuntimeError) as error:
            raise WorkbenchUnavailableError(
                "Atom reconciliation pending"
            ) from error
        self._pending_atom_events.clear()

    def _publish_watched_graph(self, batch):
        basis = self.write_request("graph_basis", batch)
        command = basis["graph"]
        if command is None:
            return
        try:
            submission = GraphPublication(
                instance_id=self.selection.instance_id,
                model_pin=self._model_pin,
                epoch=basis["epoch"],
                events=batch,
            )
            self._publish_capture(
                GRAPH_PUBLICATION_PATH, submission, graph=command
            )
        except StaleProjectionBasis as error:
            raise WorkbenchUnavailableError(
                "Graph source basis advanced"
            ) from error
        except (OSError, ValueError, RuntimeError) as error:
            raise WorkbenchUnavailableError(
                f"Graph source update pending: {error}"
            ) from error

    def _apply_atom_events(self, batch, *, retry=False):
        self._pending_atom_events.update(
            {
                (
                    event["operation"],
                    event["old_path"],
                    event["new_path"],
                ): event
                for event in batch
            }
        )
        pending = list(self._pending_atom_events.values())
        try:
            if manifest_updated(
                self._current_selection or self._admitted, pending
            ):
                self._refresh_manifest()
            try:
                self._publish_watched_atoms(pending)
            except NativeManifestChanged:
                self._refresh_manifest()
                self._publish_watched_atoms(pending)
        except StaleProjectionBasis as error:
            raise WorkbenchUnavailableError(
                "Atom source basis advanced"
            ) from error
        except WorkbenchUnavailableError:
            raise
        except (ValueError, RuntimeError) as error:
            if retry:
                raise WorkbenchUnavailableError(
                    "Atom source update pending"
                ) from error
            _LOG.warning("Atom source update pending: %s", error)
        else:
            self._pending_atom_events.clear()

    def complete_startup_archive(self):
        with self._interface_lock:
            if self._archive_complete:
                return
            try:
                try:
                    self._publish_watched_atoms([], archive=True)
                except NativeManifestChanged:
                    self._refresh_manifest()
                    self._publish_watched_atoms([], archive=True)
            except (ValueError, RuntimeError, OSError) as error:
                _LOG.warning("Archive source publication pending: %s", error)
            else:
                self._archive_complete = True

    def _publish_watched_atoms(self, batch, *, full=False, archive=False):
        selection = self._current_selection
        scope = AtomBasisRequest(
            events=batch,
            full=full,
            archive=archive,
            directories=changed_project_directories(
                selection or self._admitted, batch
            ),
            selection=selection,
        )
        base = self.write_request("atom_basis", scope.model_dump(mode="json"))
        command = base["capture"]
        if command is None:
            return
        submission = AtomPublication(
            instance_id=self.selection.instance_id,
            model_pin=self._model_pin,
            epoch=base["epoch"],
            operation=command["operation"],
            paths=command.get("paths", []),
            archive=archive,
            selection=selection,
        )
        result = self._publish_capture(
            ATOM_PUBLICATION_PATH, submission, capture=command
        )
        if result.get("accepted") is not True:
            raise WorkbenchUnavailableError("Atom facts were not published")
        return result

    def _publish_capture(
        self,
        path,
        submission,
        *,
        capture=None,
        graph=None,
        graph_after_atoms=False,
    ):
        generation = str(uuid4())
        startup = path == STARTUP_PUBLICATION_PATH
        try:
            count = 0
            if graph is not None and not graph_after_atoms:
                count = self._source.stage_graph(
                    graph, self.sql_writer, generation, start=count
                )
            if capture is not None:
                with _startup_phase("startup_atom_capture", enabled=startup):
                    count = self._source.stage_atoms(
                        capture, self.sql_writer, generation, start=count
                    )
            if graph is not None and graph_after_atoms:
                with _startup_phase("startup_graph_capture", enabled=startup):
                    count = self._source.stage_graph(
                        graph, self.sql_writer, generation, start=count
                    )
            with _startup_phase("startup_publication", enabled=startup):
                seal_capture(
                    self.sql_writer,
                    generation,
                    submission.model_dump_json(),
                    count,
                )
                return self._call(
                    "POST",
                    path,
                    json={"generation": generation},
                    headers=self._lifecycle_headers(),
                )
        finally:
            try:
                discard_capture(self.sql_writer, generation)
            except RuntimeError:
                _LOG.warning("Could not discard source upload %s", generation)

    def _refresh_manifest(self):
        try:
            self._current_selection = resolve_changed_project(
                self._admitted, self._model
            )
        except RuntimeError as error:
            raise WorkbenchUnavailableError(
                "Project Manifest validation unavailable"
            ) from error

    def _projection_arguments(self):
        fields = {}
        if self._current_selection is not None:
            fields["selection"] = PROJECT_SELECTION.dump_python(
                self._current_selection, mode="json"
            )
        return fields

    def rebuild(self, target):
        with self._interface_lock:
            try:
                return self._publish_rebuild(target)
            except NativeManifestChanged:
                self._refresh_manifest()
                return self._publish_rebuild(target)

    def _publish_rebuild(self, target):
        basis = self.write_request(
            "rebuild_basis", target, **self._projection_arguments()
        )
        graph, capture = basis["graph"], basis["capture"]
        submission = RebuildPublication(
            instance_id=self.selection.instance_id,
            model_pin=self._model_pin,
            atom_epoch=basis["atom_epoch"],
            graph_epoch=basis["graph_epoch"],
            target=target,
            selection=self._current_selection,
            has_graph=graph is not None,
            has_capture=capture is not None,
        )

        return self._publish_capture(
            REBUILD_PUBLICATION_PATH, submission, capture=capture, graph=graph
        )

    def write_request(self, operation, *args, **kwargs):
        return self._call(
            "POST",
            DATABASE_PATH,
            json={
                "operation": operation,
                "args": args,
                "kwargs": kwargs,
                "instance_id": self.selection.instance_id,
            },
            headers=self._lifecycle_headers(),
        )

    def status(self, *, include_health: bool = False):
        if not include_health:
            return self._request("status")
        result = self._request("status", include_health=True)
        return result | {"worker_runs": self.worker_runs()}

    def worker_runs(self):
        return self._orchestrator.worker_runs()

    def _call(self, method, path, **kwargs):
        try:
            response = self._http.request(method, path, **kwargs)
            envelope = response.json()
        except (httpx2.HTTPError, ValueError, RuntimeError) as error:
            raise WorkbenchUnavailableError(
                "Kernel unavailable; restart required"
            ) from error
        if isinstance(envelope, dict):
            if (
                response.is_success
                and set(envelope) == {"result"}
                and isinstance(envelope["result"], dict)
            ):
                return envelope["result"]
            fault = envelope.get("error")
            if isinstance(fault, dict) and isinstance(
                fault.get("message"), str
            ):
                errors = {
                    "manifest_changed": NativeManifestChanged,
                    "stale_projection_basis": StaleProjectionBasis,
                    "value_error": ValueError,
                    "query_error": QueryExecutionError,
                    "workbench_unavailable": WorkbenchUnavailableError,
                }
                code = fault.get("code")
                if code in errors:
                    raise errors[code](fault["message"])
                if code in {"atom_not_found", "tool_input_invalid"}:
                    raise ExplicitBlockingRuntimeFailure(
                        code, fault["message"]
                    )
        raise RuntimeError("Kernel operation failed; see process diagnostics")

    def wait(self):
        return self._process.wait()

    def close(self):
        try:
            self._http.close()
        finally:
            self._bootstrap.close()
            try:
                self._process.wait(timeout=runtime_timeout("drain"))
            except subprocess.TimeoutExpired:
                self._process.terminate()
                try:
                    self._process.wait(timeout=runtime_timeout("shutdown"))
                except subprocess.TimeoutExpired:
                    self._process.kill()
                    self._process.wait()


def _start(selection, socket, write_grant, model_pin, snapshot):
    engine = Path(__file__).resolve().parents[6]
    root = engine.parent
    paths = (engine,)
    environment = {
        **os.environ,
        "PYTHONPATH": os.pathsep.join(map(str, paths)),
        "ANECHOIC_KERNEL_WRITE_GRANT": write_grant,
    }
    command = [
        sys.executable,
        "-B",
        "-P",
        "-m",
        KERNEL_PROCESS_MODULE,
        "--socket",
        str(socket),
        "--model-generation",
        model_pin[0],
        "--model-sha256",
        model_pin[1],
        "--model-descriptor-sha256",
        model_pin[2],
        "--structure-snapshot",
        str(snapshot),
    ]
    for name in (
        "project_root",
        "control_root",
        "instance_id",
        "manifest_sha256",
        "host_project_root",
        "default_workbench_storage",
        "default_journal_storage",
    ):
        value = getattr(selection, name)
        if value is not None:
            command.extend(["--" + name.replace("_", "-"), value])
    parent, child = socketpair()
    try:
        process = subprocess.Popen(
            command, cwd=root, env=environment, stdin=child, stdout=2
        )
    except BaseException:
        parent.close()
        raise
    finally:
        child.close()
    return process, parent


def _lifecycle_records(lines):
    try:
        for line in lines:
            record = json.loads(line)
            if record is None:
                return
            yield record
    except httpx2.HTTPError as error:
        raise WorkbenchUnavailableError(
            "Lifecycle capture interrupted"
        ) from error
    raise ValueError("Incomplete lifecycle capture")


@contextmanager
def _kernel_binding(args):
    orchestrator = Orchestrator()
    with _startup_phase("startup_project_capture"):
        selection = select_project(args, reviewed_native_model())
    with ExitStack() as stack:
        with _startup_phase("startup_model_capture"):
            _, snapshot, model = stack.enter_context(
                run_manifest_runtime(selection, orchestrator=orchestrator)
            )
        current = select_project(args, model)
        if current != selection:
            raise ValueError("Project binding changed")
        admitted = with_storage_defaults(
            replace(current, structure_snapshot=snapshot),
            args.default_workbench_storage,
            args.default_journal_storage,
        )
        runtime = admitted.parameters.get("runtime", {})
        workbench = (
            runtime.get("iwe_console", runtime.get("workbench", {}))
            if isinstance(runtime, dict)
            else None
        )
        if not isinstance(workbench, dict):
            raise ValueError(
                "Project Manifest runtime.iwe_console must be a mapping"
            )
        binding = KernelBinding(
            selection=admitted,
            model_pin=model.generation_pin,
            relation_types=model.relation_types,
            inverses=model.inverses,
            requires_atom_state=model.requires_atom_state,
            requires_atom_header=model.requires_atom_header,
            requires_manifest_summary=model.declares_summary(
                "Project Manifest"
            ),
            ticket_labels=model.ticket_labels,
            status_domains=model.status_domains,
            realization_options=realization_options(admitted.root, workbench),
        )
        yield binding, orchestrator, model


@contextmanager
def kernel_client(args):
    with _kernel_binding(args) as (binding, orchestrator, model):
        selection = binding.selection
        snapshot = selection.structure_snapshot
        journal = journal_storage(selection.parameters) == "duckdb"
        watcher = watch_project(
            selection,
            snapshot,
            realization=binding.realization_options is not None,
        )
        thread = None
        rust_watcher = None
        rust_thread = None
        try:
            rust_watcher = RustEvents(selection)
            with _open_kernel(args, binding, model, orchestrator) as client:
                stopped, thread = relay_source_events(
                    client, watcher, journal=journal
                )
                try:
                    rust_thread = relay_rust_events(
                        client, rust_watcher, stopped, _send_events
                    )
                    yield client
                finally:
                    stopped.set()
                    watcher.close()
                    thread.join()
                    if rust_thread is not None:
                        rust_thread.join()
        finally:
            if thread is None:
                watcher.close()
            if rust_watcher is not None:
                rust_watcher.close()


@contextmanager
def _open_kernel(args, binding, model, orchestrator):
    snapshot = binding.selection.structure_snapshot
    with TemporaryDirectory(prefix="anechoic-db-", dir="/tmp") as directory:
        socket = Path(directory).resolve() / "db.sock"
        write_grant = token_urlsafe(32)
        with (
            closing(SourceProviders(args, snapshot)) as source,
            httpx2.Client(
                transport=httpx2.HTTPTransport(uds=str(socket)),
                base_url="http://anechoic-kernel",
                trust_env=False,
                timeout=None,
            ) as http,
        ):
            writer = KernelWrite(
                socket,
                args.instance_id,
                write_grant=write_grant,
                timeout=runtime_timeout("request"),
            )
            client = KernelClient(
                args,
                _start(
                    args,
                    socket,
                    write_grant,
                    binding.model_pin,
                    snapshot,
                ),
                http,
                socket,
                writer,
                orchestrator,
                snapshot,
                source,
            )
            try:
                client.start(binding, model)
                yield client
            finally:
                client.close()
