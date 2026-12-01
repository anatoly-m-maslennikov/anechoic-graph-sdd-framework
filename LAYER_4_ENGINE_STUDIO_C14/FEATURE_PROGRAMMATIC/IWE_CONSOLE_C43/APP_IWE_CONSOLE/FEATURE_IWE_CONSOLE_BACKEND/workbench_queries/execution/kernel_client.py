"""Call the Kernel that owns the selected Project's database."""

from contextlib import contextmanager
from dataclasses import replace
from functools import partial
from itertools import chain
import json
import logging
import os
from pathlib import Path
from secrets import token_urlsafe
from socket import socketpair
import subprocess
import sys
from tempfile import TemporaryDirectory
import threading
from time import sleep

import httpx2

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.MANIFEST_RUNTIME_C62.MANIFEST_RUNTIME_C62__shared import (
    run_manifest_runtime,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.MANIFEST_RUNTIME_C62.model_host_CS2.model_host_CS2__shared import (
    reviewed_native_model,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.ORCHESTRATOR_C66.ORCHESTRATOR_C66__shared import (
    Orchestrator,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    realization_options,
    select_project,
    with_storage_defaults,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.manifest_pin__pub import (
    NativeManifestChanged,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.journal.journal__shared import (
    journal_storage,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.watch.watch__shared import (
    changed_project_directories,
    watch_project,
)
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    SOURCE_SOCKET_NAME,
    ExplicitBlockingRuntimeFailure,
    SourceSocket,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    DATABASE_OPERATIONS,
    ATOM_PUBLICATION_PATH,
    DATABASE_PATH,
    HEALTH_PATH,
    LIFECYCLE_REQUEST_PATH,
    KERNEL_PROCESS_MODULE,
    PROJECT_SELECTION,
    KernelBinding,
    AtomBasisRequest,
    AtomPublication,
    QueryExecutionError,
    StaleProjectionBasis,
    WorkbenchUnavailableError,
)
from FEATURE_PROGRAMMATIC.DATABASE_READ_WRITE.kernel_write__pub import (
    KernelWrite,
)
from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout

from .project_events import (
    manifest_updated,
    relay_source_events,
    resolve_changed_project,
)
from .source_dispatch import atom_frames, source_dispatch


_LOG = logging.getLogger(__name__)
_OPERATIONS = frozenset(DATABASE_OPERATIONS) - {
    "atom_basis",
    "status",
    "source_events",
}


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
    ):
        self.selection = selection
        self._process, self._bootstrap = process
        self._http = http
        self._source = SourceSocket(
            database_socket.with_name(SOURCE_SOCKET_NAME)
        )
        self.database_socket = database_socket
        self.sql_writer = sql_writer
        self._orchestrator = orchestrator
        self.lifecycle_snapshot = snapshot
        self._interface_lock = threading.RLock()
        self._pending_atom_events = {}

    @property
    def available(self):
        return self._process.poll() is None

    @property
    def pid(self):
        return self._process.pid

    def start(self, binding: KernelBinding, model, source):
        self._admitted = binding.selection
        self._model_pin = binding.model_pin
        self._current_selection = None
        self._model = model
        with self._bootstrap.makefile("rwb") as channel:
            channel.write(binding.model_dump_json().encode() + b"\n")
            source.startup_capture(binding, channel)
            channel.flush()
            if binding.realization_options is not None:
                source.startup_graph(binding, channel)
        expected = {
            "ready": True,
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
        return self.write_request("complete_lifecycle", outcome)

    def source_events(self, batch):
        with self._interface_lock:
            if batch:
                self._apply_atom_events(batch)
            return self.write_request("source_events", batch)

    def _apply_atom_events(self, batch):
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
            _LOG.warning("Atom source update pending: %s", error)
        else:
            self._pending_atom_events.clear()

    def _publish_watched_atoms(self, batch):
        selection = self._current_selection
        scope = AtomBasisRequest(
            events=batch,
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
            selection=selection,
        )
        with atom_frames(self._source, command) as frames:
            return self._call(
                "POST",
                ATOM_PUBLICATION_PATH,
                content=chain(
                    (submission.model_dump_json().encode() + b"\n",), frames
                ),
                headers={
                    **self._lifecycle_headers(),
                    "Content-Type": "application/x-ndjson",
                },
            )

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
                return self.write_request(
                    "rebuild", target, **self._projection_arguments()
                )
            except NativeManifestChanged:
                self._refresh_manifest()
                return self.write_request(
                    "rebuild", target, **self._projection_arguments()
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
    selection = select_project(args, reviewed_native_model())
    with run_manifest_runtime(selection, orchestrator=orchestrator) as (
        _,
        snapshot,
        model,
    ):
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
        try:
            with _open_kernel(args, binding, model, orchestrator) as client:
                stopped, thread = relay_source_events(
                    client, watcher, journal=journal
                )
                try:
                    yield client
                finally:
                    stopped.set()
        finally:
            watcher.close()
            if thread is not None:
                thread.join()


@contextmanager
def _open_kernel(args, binding, model, orchestrator):
    snapshot = binding.selection.structure_snapshot
    with TemporaryDirectory(prefix="anechoic-db-", dir="/tmp") as directory:
        socket = Path(directory).resolve() / "db.sock"
        write_grant = token_urlsafe(32)
        with (
            source_dispatch(
                socket.with_name(SOURCE_SOCKET_NAME), args, snapshot
            ) as source,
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
            )
            try:
                client.start(binding, model, source)
                yield client
            finally:
                client.close()
