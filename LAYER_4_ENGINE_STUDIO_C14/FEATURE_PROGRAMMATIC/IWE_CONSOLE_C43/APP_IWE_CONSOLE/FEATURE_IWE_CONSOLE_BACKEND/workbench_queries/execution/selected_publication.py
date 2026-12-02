"""Admit and publish Atom facts to the explicitly selected database process."""

import json
import logging
import os
import re
import subprocess
from base64 import b64encode
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from time import sleep
from uuid import uuid4
from secrets import token_urlsafe

from pydantic import ConfigDict, Field
from pydantic.dataclasses import dataclass

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read import (
    KernelReadError,
    open_read,
)
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.write import (
    KernelWriteError,
    open_write,
)
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.framing import CAPTURE_PART_BYTES
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_basis__pub import (
    capture_request,
)
from FEATURE_PROGRAMMATIC.watcher_history.watcher_history import (
    selected_observation_owner,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    PROJECT_SELECTION,
    QueryExecutionError,
    StaleProjectionBasis,
    WatcherBatchAck,
    WatcherBatchReply,
    WorkbenchUnavailableError,
)
from runtime_settings_CS7.runtime_settings_CS7__public import (
    remaining_timeout,
    runtime_deadline,
    runtime_timeout,
)

_LOG = logging.getLogger(__name__)
_NO_UPLOAD_ALLOWANCE = object()
_GRAPH_CHUNK_BYTES = 1024 * 1024
_OPERATIONS = {
    "startup_publication": "C45",
    "atom_publication": "C45",
    "atom_basis": "C45",
    "rebuild_basis": "C45",
    "rebuild_publication": "C45",
    "select": "C111",
}

_EMPTY_ATOM_SCOPE = {
    "events": [],
    "directories": [],
    "full": False,
    "archive": False,
}


@dataclass(frozen=True, config=ConfigDict(strict=True))
class _SelectedCredential:
    socket_path: Path
    instance_id: str
    component: str
    operations: tuple[str, ...]
    token: str = Field(repr=False)


_WORKBENCH_DIRECT = ("run", "page", "check", "schema", "load", "saved_list")
_WORKBENCH_INTERFACE = (
    "query_log_list",
    "query_log_get",
    "workspace_open",
    "workspace_list",
    "workspace_get",
    "view_create",
    "view_duplicate",
    "view_list",
    "view_get",
    "view_update",
    "view_run",
    "view_check",
    "view_fetch",
    "view_focus",
    "view_rename",
    "view_remove",
)
_WORKBENCH_SAVE = ("run_save", "view_run_save", "save_view", "view_save")
_EXPORT_DIRECTORY = Path(".anechoic_tmp/workbench/query_results")


def _effective_operation(operation, args, kwargs):
    if operation == "interface_call":
        if len(args) != 2 or kwargs or not isinstance(args[1], dict):
            raise ValueError(
                "Expected one Workbench interface operation and arguments"
            )
        name, options = args
        if name == "view_save":
            return name
        if name not in _WORKBENCH_INTERFACE:
            raise ValueError("Unknown Workbench interface operation")
    elif operation == "save_view" or operation in _WORKBENCH_DIRECT:
        name, options = operation, kwargs
    else:
        raise WorkbenchUnavailableError("C115 operation is unavailable")
    if name in ("run", "view_run"):
        save = options.get("save", False)
        if type(save) is not bool:
            raise ValueError("save must be a boolean")
        if save:
            return f"{name}_save"
    return name


def selected_kernel():
    kernel = os.environ.get("ANECHOIC_DATABASE_KERNEL", "Current")
    if kernel not in ("Current", "C115"):
        raise ValueError("Database kernel must be Current or C115")
    return kernel


def pin_selected_schema_mode(selection):
    parameters = selection.parameters
    runtime = parameters.get("runtime", {})
    if not isinstance(runtime, dict):
        raise ValueError("Project Manifest runtime must be a mapping")
    key = (
        "workbench"
        if "workbench" in runtime and "iwe_console" not in runtime
        else "iwe_console"
    )
    workbench = runtime.get(key, {})
    if not isinstance(workbench, dict):
        raise ValueError(
            "Project Manifest runtime.iwe_console must be a mapping"
        )
    mode = workbench.get("schema_mode", 2)
    if type(mode) is not int or mode != 2:
        raise ValueError(
            "Selected C115 requires observed Header schema mode 2"
        )
    return replace(
        selection,
        parameters={
            **parameters,
            "runtime": {**runtime, key: {**workbench, "schema_mode": mode}},
        },
    )


def _catalog(binding):
    directory, fingerprint, digest = binding.model_pin
    root = Path(directory)
    model = (root / "model.json").read_bytes()
    structure = binding.selection.structure_snapshot.read_bytes()
    descriptor = json.loads(model)
    if (
        sha256(model).hexdigest() != digest
        or descriptor["model_sha256"] != fingerprint
    ):
        raise ValueError("Lifecycle Model descriptor differs from Runtime pin")
    modules = {}
    if "module_sources" not in descriptor:
        for name, expected in descriptor["modules"].items():
            if Path(name).name != name or not name.endswith(".py"):
                raise ValueError("Invalid lifecycle Model module name")
            raw = (root / "anechoic_runtime_model" / name).read_bytes()
            if sha256(raw).hexdigest() != expected:
                raise ValueError(
                    "Lifecycle Model module differs from Runtime pin"
                )
            modules[name] = raw.decode("utf-8")
    return {
        "model": model.decode("utf-8"),
        "structure": structure.decode("utf-8"),
        "modules": modules,
    }


def _executable():
    binary = Path(os.environ.get("ANECHOIC_C115_BINARY", ""))
    if (
        not binary.is_absolute()
        or not binary.is_file()
        or not os.access(binary, os.X_OK)
    ):
        raise WorkbenchUnavailableError(
            "C115 requires an absolute executable ANECHOIC_C115_BINARY"
        )
    return binary


def _encode_fact(record):
    return (
        json.dumps(
            record, ensure_ascii=False, separators=(",", ":"), allow_nan=False
        )
        + "\n"
    ).encode("utf-8")


def _observation_frames(receipt):
    watcher_mode, watcher = receipt.get("watcher", (None, ()))
    yield _encode_fact(
        (
            "publication_facts",
            {
                "watcher": watcher_mode,
                "live_runs": "live_runs" in receipt,
                "runtime_diagnostics": "runtime_diagnostics" in receipt,
                "audit_roles": [],
            },
        )
    )
    for row in watcher:
        yield _encode_fact(("change_log", row))
    for role in ("live_runs", "runtime_diagnostics"):
        for row in receipt.get(role, ()):
            yield _encode_fact((role, row))
    yield _encode_fact(("publication_facts_end", None))


def _checked_rebuild_allowance(allowance, basis, capture, graph, catalog):
    if allowance is _NO_UPLOAD_ALLOWANCE:
        return None
    if (
        not isinstance(allowance, dict)
        or set(allowance)
        != {
            "basis_sha256",
            "max_bytes",
            "max_parts",
            "part_bytes",
            "graph_encoding",
        }
        or basis.get("scope") != "all"
        or basis.get("resolved_target") != "all"
        or basis.get("target") not in ("all", "main.all")
        or basis.get("has_capture") is not True
        or basis.get("has_graph") is not True
        or basis.get("catalog_generation") != catalog
        or type(basis.get("atom_epoch")) is not int
        or type(basis.get("graph_epoch")) is not int
        or capture is None
        or graph is None
        or allowance["graph_encoding"] != "chunked_base64_v1"
        or type(allowance["part_bytes"]) is not int
        or allowance["part_bytes"] != CAPTURE_PART_BYTES
        or type(allowance["max_bytes"]) is not int
        or allowance["max_bytes"] <= 8192 * CAPTURE_PART_BYTES
        or type(allowance["max_parts"]) is not int
        or allowance["max_parts"]
        != (allowance["max_bytes"] + CAPTURE_PART_BYTES - 1)
        // CAPTURE_PART_BYTES
        or not isinstance(allowance["basis_sha256"], str)
        or re.fullmatch(r"[0-9a-f]{64}", allowance["basis_sha256"]) is None
    ):
        raise WorkbenchUnavailableError(
            "Invalid C115 rebuild upload allowance"
        )
    return {
        "target": basis["target"],
        **{
            key: allowance[key]
            for key in ("basis_sha256", "max_bytes", "max_parts")
        },
    }


def _graph_chunks(pieces):
    pending = bytearray()
    digest = sha256()
    byte_count = 0
    ordinal = 0
    finished = False

    def record():
        return _encode_fact(
            (
                "graph_chunk",
                {
                    "ordinal": ordinal,
                    "data": b64encode(pending).decode("ascii"),
                },
            )
        )

    for piece in pieces:
        if not piece:
            continue
        if finished or piece.find(b"\n", 0, len(piece) - 1) != -1:
            raise KernelWriteError("Unexpected trailing Graph capture bytes")
        finished = piece.endswith(b"\n")
        digest.update(piece)
        byte_count += len(piece)
        remaining = memoryview(piece)
        while remaining:
            length = min(len(remaining), _GRAPH_CHUNK_BYTES - len(pending))
            pending.extend(remaining[:length])
            remaining = remaining[length:]
            if len(pending) == _GRAPH_CHUNK_BYTES:
                yield record()
                pending.clear()
                ordinal += 1
    if not finished:
        raise KernelWriteError("Incomplete Graph capture response")
    if pending:
        yield record()
        ordinal += 1
    yield _encode_fact(
        (
            "graph_end",
            {
                "chunk_count": ordinal,
                "byte_count": byte_count,
                "sha256": digest.hexdigest(),
            },
        )
    )


class WatcherCommitUnconfirmed(WorkbenchUnavailableError):
    """The exact commit may have reached C115."""


def _commit_watcher(upload, *, rebuild_target=None):
    try:
        return upload.commit(rebuild_target=rebuild_target)
    except KernelWriteError as error:
        if error.receipt.get("code"):
            raise
    try:
        return upload.commit(rebuild_target=rebuild_target)
    except KernelWriteError as error:
        raise WatcherCommitUnconfirmed(
            "C115 watcher commit could not be confirmed"
        ) from error


def _continuation_selection(selection):
    record = PROJECT_SELECTION.dump_python(selection, mode="json")
    return {**record, "structure_snapshot": None}


class SelectedContinuity:
    def __init__(self, predecessor, expected, root_identity):
        if predecessor.committed_launch_id is None:
            raise WorkbenchUnavailableError(
                "Predecessor startup is unconfirmed"
            )
        self._observations = predecessor._observations
        self.authority = self._observations.continuity_handle
        self._expected = _continuation_selection(expected)
        self._root_identity = root_identity
        self._predecessor_catalog = predecessor.catalog_id
        self._predecessor_launch = predecessor.committed_launch_id
        self._handoff_id = str(uuid4())
        self._record = None

    def status(self):
        return self._observations.continuity_status()["state"]

    def bind(self, binding, catalog_id, structure):
        root = binding.selection.root
        info = root.stat()
        selected = _continuation_selection(binding.selection)
        if (
            selected != self._expected
            or root.resolve(strict=True) != root
            or (info.st_dev, info.st_ino) != self._root_identity
        ):
            raise WorkbenchUnavailableError(
                "Selected successor binding changed"
            )
        encoded = json.dumps(
            selected,
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
        ).encode("utf-8")
        successor = {
            "selection_sha256": sha256(encoded).hexdigest(),
            "manifest_sha256": binding.selection.manifest_sha256,
            "model_fingerprint": binding.model_pin[1],
            "model_descriptor_sha256": binding.model_pin[2],
            "structure_sha256": sha256(structure).hexdigest(),
            "catalog_generation": catalog_id,
            "root_device": info.st_dev,
            "root_inode": info.st_ino,
        }
        if self._record is not None:
            if (
                self.status() != "pending"
                or self._record["successor"] != successor
            ):
                raise WorkbenchUnavailableError(
                    "Selected handoff cannot be reused"
                )
            return self._record
        witness = self._observations.seal_continuation(
            self._handoff_id, successor
        )
        self._record = {
            "handoff_id": self._handoff_id,
            "predecessor_catalog": self._predecessor_catalog,
            "predecessor_launch_id": self._predecessor_launch,
            "successor": successor,
            "witness": witness,
        }
        return self._record


class SelectedPublication:
    def __init__(self, socket, binding, *, continuation=None):
        self.socket = socket
        self.binding = binding
        self.instance = binding.selection.instance_id
        self.catalog = _catalog(binding)
        structure = self.catalog["structure"].encode("utf-8")
        self.catalog_id = sha256(
            binding.model_pin[2].encode("ascii") + structure
        ).hexdigest()
        self._startup_generation = str(uuid4())
        self.committed_launch_id = None
        self.catalog_check = None
        continuation_options = {}
        if continuation is not None:
            continuation_options = {
                "continuity_authority": continuation.authority,
                "continuation": continuation.bind(
                    binding, self.catalog_id, structure
                ),
            }
        self._observations = selected_observation_owner(
            binding.selection,
            self.catalog_id,
            launch_id=self._startup_generation,
            model_pin=binding.model_pin,
            **continuation_options,
        )
        self._continuation = continuation
        self.selection = PROJECT_SELECTION.dump_python(
            binding.selection, mode="json"
        )
        self._grants = {
            operation: _SelectedCredential(
                self.socket,
                self.instance,
                component,
                (operation,),
                token_urlsafe(32),
            )
            for operation, component in _OPERATIONS.items()
        }
        self.lifecycle_catalog_grant = self._grants["select"]
        options = binding.model_dump(
            mode="json", include={"realization_options"}
        )["realization_options"]
        self._graph_options = (
            dict(
                zip(
                    ("python_roots", "include", "python_image_imports"),
                    options,
                    strict=True,
                )
            )
            if options is not None
            else None
        )
        self._workbench_grants = {
            operations: _SelectedCredential(
                self.socket,
                self.instance,
                "C45",
                operations,
                token_urlsafe(32),
            )
            for operations in (
                _WORKBENCH_DIRECT + _WORKBENCH_INTERFACE,
                _WORKBENCH_SAVE,
            )
        }
        self._basis = open_read(
            socket,
            self.instance,
            credential=self._grants["atom_basis"],
            timeout=runtime_timeout("request"),
        )
        self._rebuild_basis = open_read(
            socket,
            self.instance,
            credential=self._grants["rebuild_basis"],
            timeout=runtime_timeout("request"),
        )

    def launch(self):
        binary = _executable()
        extensions = Path(
            os.environ.get("ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY", "")
        )
        if not extensions.is_absolute() or not extensions.is_dir():
            raise WorkbenchUnavailableError(
                "C115 requires an absolute DuckPGQ extension directory"
            )
        grants = [(grant.operations, grant) for grant in self._grants.values()]
        grants.extend(self._workbench_grants.items())
        config = {
            "instance_id": self.instance,
            "grants": [
                {
                    "component": grant.component,
                    "token": grant.token,
                    "operations": operations,
                }
                for operations, grant in grants
            ],
            "publication": {
                "kernel": "C115",
                "socket": str(self.socket),
                "selection": self.selection,
                "model_pin": self.binding.model_pin,
                "structure_sha256": sha256(
                    self.catalog["structure"].encode("utf-8")
                ).hexdigest(),
                **(
                    {"realization_options": self._graph_options}
                    if self._graph_options is not None
                    else {}
                ),
                "status_domains": {
                    family: sorted(values)
                    for family, values in self.binding.status_domains.items()
                },
            },
        }
        data = json.dumps(config).encode("utf-8")
        if len(data) > 16384:
            raise WorkbenchUnavailableError(
                "C115 Runtime grant exceeds 16 KiB"
            )
        parent = self.socket.parent
        grant_file = parent / "grant.json"
        fd = os.open(grant_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
        return subprocess.Popen(
            [
                binary,
                parent / "project.duckdb",
                self.socket,
                self.instance,
                grant_file,
                extensions,
                "--await-startup",
            ],
            stdin=subprocess.DEVNULL,
            stdout=2,
        ), None

    def start(self, source, process):
        """Prove startup readiness through C45’s scoped Atom basis."""
        deadline = runtime_deadline("request")
        while process.poll() is None and remaining_timeout(deadline) != 0:
            try:
                self._basis.atom_basis(_EMPTY_ATOM_SCOPE)
            except KernelReadError as error:
                if error.code == "workbench_unavailable":
                    break
                if error.code is not None:
                    raise
                sleep(0.05)
            else:
                raise WorkbenchUnavailableError(
                    "C115 startup was already committed"
                )
        else:
            raise WorkbenchUnavailableError(
                "C115 did not reach startup admission"
            )

        capture = capture_request(
            self.binding.selection, self.binding.status_domains
        )
        capture["defer_archives"] = []
        receipt = self._publish(
            source,
            "startup_publication",
            capture,
            {
                "capture": {
                    "instance_id": self.instance,
                    "model_pin": self.binding.model_pin,
                    "selection": self.selection,
                },
                "catalog": self.catalog,
            },
            facts=self._observations(
                self.instance, self.catalog_id, 0, "startup"
            ),
            generation=self._startup_generation,
        )
        basis = self._read_atom_basis(_EMPTY_ATOM_SCOPE)
        if (
            receipt["catalog_generation"] != basis["catalog_generation"]
            or receipt["atom_epoch"] != basis["atom_epoch"]
            or basis["atom_epoch"] != 1
            or basis["capture"] is not None
        ):
            raise WorkbenchUnavailableError(
                "C115 startup catalog or Atom epoch differs"
            )
        if self._continuation is not None:
            self._observations.confirm_continuation()
            self._continuation = None
        self.committed_launch_id = self._startup_generation
        self.catalog = None

    def prepare_continuation(self, expected, root_identity):
        return SelectedContinuity(self, expected, root_identity)

    def close_continuity(self):
        self._observations.close_continuity()

    def workbench_operation(self, operation, args, kwargs):
        effective = _effective_operation(operation, args, kwargs)
        grant = next(
            grant
            for names, grant in self._workbench_grants.items()
            if effective in names
        )
        writer = open_write(
            self.socket,
            self.instance,
            credential=grant,
            timeout=runtime_timeout("request"),
        )
        try:
            value = writer.operation(operation, args, kwargs)
        except KernelWriteError as error:
            code = error.receipt.get("code")
            if code == "value_error":
                raise ValueError(str(error)) from error
            if code == "query_error":
                raise QueryExecutionError(str(error)) from error
            raise WorkbenchUnavailableError(str(error)) from error
        artifact = value.get("result_file")
        if artifact is not None:
            path = Path(artifact["path"])
            if path.parent != _EXPORT_DIRECTORY or path.name == "..":
                raise WorkbenchUnavailableError(
                    "Invalid C115 Result export path"
                )
            artifact["path"] = str(self.socket.parent / path)
        return value

    def _read_atom_basis(self, scope):
        basis = self._basis.atom_basis(scope)
        if (
            basis["catalog_generation"] != self.catalog_id
            or basis["model_pin"] != list(self.binding.model_pin)
            or type(basis["atom_epoch"]) is not int
        ):
            raise WorkbenchUnavailableError(
                "C115 Atom basis differs from the admitted Runtime"
            )
        return basis

    def _watcher_delivery(self, atom_epoch, batch, events, sequence):
        response = self._observations(
            self.instance,
            self.catalog_id,
            atom_epoch,
            "watcher_batch",
            batch=batch,
            events=events,
            owner_epoch=self.committed_launch_id,
            delivery_sequence=sequence,
        )
        try:
            status = WatcherBatchReply.model_validate(
                {
                    "receipt": response["delivery_receipt"],
                    "sql_state": response["sql_state"],
                    "delivery_state": response["delivery_state"],
                }
            )
        except (KeyError, TypeError, ValueError) as error:
            raise WorkbenchUnavailableError(
                "Invalid selected watcher receipt"
            ) from error
        receipt = status.receipt
        if (
            response.get("basis")
            != (self.instance, self.catalog_id, atom_epoch, "watcher_batch")
            or receipt.instance_id != self.instance
            or receipt.manifest_sha256
            != self.binding.selection.manifest_sha256
            or receipt.owner_epoch != self.committed_launch_id
            or receipt.delivery_sequence != sequence
            or receipt.batch_id != batch
        ):
            raise WorkbenchUnavailableError(
                "Selected watcher receipt binding differs"
            )
        return status, response

    def admit_watcher(self, batch, events, sequence):
        try:
            basis = self._read_atom_basis(_EMPTY_ATOM_SCOPE)
        except KernelReadError as error:
            raise WorkbenchUnavailableError(str(error)) from error
        status, _ = self._watcher_delivery(
            basis["atom_epoch"], batch, events, sequence
        )
        return status

    def mark_watcher_sql(self, receipt, state):
        self._observations.mark_sql_state(
            receipt.model_dump(mode="json"), state
        )

    def acknowledge_watcher(self, receipt, disposition):
        expected = WatcherBatchAck(receipt=receipt, disposition=disposition)
        try:
            result = WatcherBatchAck.model_validate(
                self._observations.ack(
                    receipt.model_dump(mode="json"), disposition
                )
            )
        except ValueError as error:
            raise WorkbenchUnavailableError(
                "Invalid selected watcher acknowledgement"
            ) from error
        if result != expected:
            raise WorkbenchUnavailableError(
                "Selected watcher acknowledgement binding differs"
            )

    def publish_atoms(self, source, scope, *, watcher_receipt=None):
        try:
            basis = self._read_atom_basis(scope)
            command = basis["capture"]
            if command is None:
                return None
            facts = None
            if watcher_receipt is not None:
                status, facts = self._watcher_delivery(
                    basis["atom_epoch"],
                    watcher_receipt.batch_id,
                    scope["events"],
                    watcher_receipt.delivery_sequence,
                )
                if (
                    status.receipt != watcher_receipt
                    or status.delivery_state != "active"
                    or status.sql_state != "uncommitted"
                    or facts.get("batch") != watcher_receipt.batch_id
                    or "watcher" not in facts
                ):
                    raise WorkbenchUnavailableError(
                        "Selected watcher facts are unavailable"
                    )
            receipt = self._publish(
                source,
                "atom_publication",
                command,
                {
                    "catalog_generation": basis["catalog_generation"],
                    "atom_epoch": basis["atom_epoch"],
                    "scope": scope,
                    "operation": command["operation"],
                    "paths": command.get("paths", []),
                },
                facts=facts,
            )
            if (
                receipt["catalog_generation"] != self.catalog_id
                or receipt["atom_epoch"] != basis["atom_epoch"] + 1
            ):
                error = (
                    WatcherCommitUnconfirmed
                    if watcher_receipt is not None
                    else WorkbenchUnavailableError
                )
                raise error("C115 Atom commit receipt differs from its basis")
            return receipt
        except (KernelReadError, KernelWriteError) as error:
            code = (
                error.code
                if isinstance(error, KernelReadError)
                else error.receipt.get("code")
            )
            if code == "stale_projection_basis":
                raise StaleProjectionBasis(str(error)) from error
            raise WorkbenchUnavailableError(str(error)) from error

    def rebuild_basis(self, target):
        try:
            result = self._rebuild_basis.rebuild_basis(target)
            if "upload_allowance" in result:
                basis = result.get("basis")
                if (
                    not isinstance(basis, dict)
                    or basis.get("target") != target
                ):
                    raise WorkbenchUnavailableError(
                        "C115 rebuild upload target changed"
                    )
            return result
        except KernelReadError as error:
            if error.code == "value_error":
                raise ValueError(str(error)) from error
            raise WorkbenchUnavailableError(str(error)) from error

    def publish_rebuild(
        self,
        source,
        submission,
        *,
        capture,
        graph,
        watcher_receipt=None,
        upload_allowance=_NO_UPLOAD_ALLOWANCE,
    ):
        if graph is not None:
            if (
                self._graph_options is None
                or graph["options"] != self._graph_options
            ):
                raise WorkbenchUnavailableError(
                    "Rebuild Graph options differ from the Runtime pin"
                )
            graph = {**graph, "options": self.binding.realization_options}
        basis = submission["basis"]
        target = basis["resolved_target"]
        allowance = _checked_rebuild_allowance(
            upload_allowance, basis, capture, graph, self.catalog_id
        )
        facts = None
        if watcher_receipt is not None and target not in {
            "change_log",
            "import_edges",
        }:
            raise WorkbenchUnavailableError(
                "Invalid watcher reconciliation target"
            )
        if target in {"all", "change_log", "live_runs", "runtime_diagnostics"}:
            facts = self._observations(
                self.instance,
                basis["catalog_generation"],
                basis["atom_epoch"],
                target,
            )
        if (
            watcher_receipt is not None
            and target == "change_log"
            and (
                facts.get("basis")
                != (
                    self.instance,
                    self.catalog_id,
                    basis["atom_epoch"],
                    "change_log",
                )
                or facts.get("watcher", (None,))[0] != "snapshot"
            )
        ):
            raise WorkbenchUnavailableError(
                "Verified watcher snapshot is unavailable"
            )
        try:
            return self._publish(
                source,
                "rebuild_publication",
                capture,
                submission,
                graph=graph,
                rebuild_target=basis["target"],
                facts=facts,
                allowance=allowance,
                watcher_commit=watcher_receipt is not None,
            )
        except KernelWriteError as error:
            code = error.receipt.get("code")
            if code == "stale_projection_basis":
                raise StaleProjectionBasis(str(error)) from error
            if code == "value_error":
                raise ValueError(str(error)) from error
            raise WorkbenchUnavailableError(str(error)) from error

    def _publish(
        self,
        source,
        operation,
        capture,
        submission,
        *,
        graph=None,
        rebuild_target=None,
        facts=None,
        allowance=None,
        generation=None,
        watcher_commit=False,
    ):
        generation = generation or str(uuid4())
        writer = open_write(
            self.socket,
            self.instance,
            credential=self._grants[operation],
            timeout=runtime_timeout("request"),
        )
        upload = writer.upload(generation, allowance=allowance)
        try:
            if facts is not None:
                upload.append(_observation_frames(facts))
            if graph is not None:
                if allowance is None:
                    source.transfer_graph(graph, upload.append)
                else:
                    source.transfer_graph(
                        graph,
                        lambda pieces: upload.append(_graph_chunks(pieces)),
                    )
            if capture is not None:
                source.transfer_atoms(capture, upload.append)
            upload.seal(submission, fact_prefix=facts is not None)
            if self.catalog_check is not None:
                self.catalog_check()
            if watcher_commit or (facts is not None and "batch" in facts):
                return _commit_watcher(upload, rebuild_target=rebuild_target)
            return upload.commit(rebuild_target=rebuild_target)
        except BaseException:
            try:
                upload.discard()
            except KernelWriteError as error:
                if error.receipt.get("code") != "publication_state_conflict":
                    _LOG.warning(
                        "Could not discard C115 source upload %s", generation
                    )
            raise
