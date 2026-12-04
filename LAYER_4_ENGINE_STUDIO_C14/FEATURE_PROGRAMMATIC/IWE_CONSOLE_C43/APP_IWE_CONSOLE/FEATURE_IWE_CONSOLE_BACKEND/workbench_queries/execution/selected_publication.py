"""Admit and publish Atom facts to the explicitly selected database process."""

import logging
import os
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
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
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_basis__pub import (
    capture_request,
)
from FEATURE_PROGRAMMATIC.watcher_history.watcher_history import (
    selected_observation_owner,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    PROJECT_SELECTION,
    WorkbenchUnavailableError,
)

from ._publication_frames import graph_chunks as _graph_chunks
from ._publication_frames import observation_frames as _observation_frames
from ._selected_binding import SelectedContinuity, _catalog
from ._selected_rebuild import (
    _NO_UPLOAD_ALLOWANCE,
    publish_rebuild,
    rebuild_basis,
)
from ._selected_startup import launch, start
from ._selected_watcher_delivery import (
    acknowledge_watcher,
    publish_atoms,
    watcher_delivery,
)
from ._selected_workbench import (
    _WORKBENCH_DIRECT,
    _WORKBENCH_INTERFACE,
    _WORKBENCH_SAVE,
    workbench_operation,
)

_LOG = logging.getLogger(__name__)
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


class PublicationCommitUnconfirmed(WorkbenchUnavailableError):
    """The exact publication commit may have reached C115."""


class WatcherCommitUnconfirmed(PublicationCommitUnconfirmed):
    """The exact commit may have reached C115."""


def _commit_watcher(upload, *, rebuild_target=None):
    try:
        return upload.commit(rebuild_target=rebuild_target)
    except KernelWriteError as error:
        if not error.outcome_unknown:
            raise
        raise WatcherCommitUnconfirmed(
            "C115 watcher commit could not be confirmed"
        ) from error


def _commit_publication(upload, *, rebuild_target, watcher):
    if watcher:
        return _commit_watcher(upload, rebuild_target=rebuild_target)
    try:
        return upload.commit(rebuild_target=rebuild_target)
    except KernelWriteError as error:
        if not error.outcome_unknown:
            raise
        raise PublicationCommitUnconfirmed(
            "C115 publication commit could not be confirmed"
        ) from error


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
        self.outcome_unknown = False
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
        )
        self._rebuild_basis = open_read(
            socket,
            self.instance,
            credential=self._grants["rebuild_basis"],
        )

    def launch(self):
        return launch(self)

    def start(self, source, process):
        """Prove startup readiness through C45’s scoped Atom basis."""
        start(self, source, process, _EMPTY_ATOM_SCOPE, capture_request)

    def prepare_continuation(self, expected, root_identity):
        if self.outcome_unknown:
            raise WorkbenchUnavailableError(
                "Previous C115 publication outcome is unknown"
            )
        return SelectedContinuity(self, expected, root_identity)

    def close_continuity(self):
        self._observations.close_continuity()

    def workbench_operation(self, operation, args, kwargs):
        return workbench_operation(self, operation, args, kwargs)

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
        return watcher_delivery(self, atom_epoch, batch, events, sequence)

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
        acknowledge_watcher(self, receipt, disposition)

    def publish_atoms(self, source, scope, *, watcher_receipt=None):
        return publish_atoms(
            self,
            source,
            scope,
            watcher_receipt=watcher_receipt,
            unconfirmed=WatcherCommitUnconfirmed,
        )

    def rebuild_basis(self, target):
        return rebuild_basis(self, target)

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
        return publish_rebuild(
            self,
            source,
            submission,
            capture=capture,
            graph=graph,
            watcher_receipt=watcher_receipt,
            upload_allowance=upload_allowance,
        )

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
        if self.outcome_unknown:
            raise WorkbenchUnavailableError(
                "Previous C115 publication outcome is unknown"
            )
        generation = generation or str(uuid4())
        writer = open_write(
            self.socket,
            self.instance,
            credential=self._grants[operation],
        )
        upload = writer.upload(generation, allowance=allowance)
        commit_started = False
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
            commit_started = True
            return _commit_publication(
                upload,
                rebuild_target=rebuild_target,
                watcher=watcher_commit
                or (facts is not None and "batch" in facts),
            )
        except BaseException as error:
            self._settle_failed_upload(
                upload,
                error,
                commit_started,
                (
                    lambda: writer.upload(
                        generation, allowance=allowance
                    ).discard(),
                    generation,
                ),
            )
            raise

    def _settle_failed_upload(self, upload, error, commit_started, cleanup):
        """Keep cleanup separate from a failed pre-commit operation."""
        known_refusal = (
            isinstance(error, KernelWriteError) and not error.outcome_unknown
        )
        if (
            getattr(upload, "outcome_unknown", False) is True
            or (isinstance(error, KernelWriteError) and error.outcome_unknown)
            or (commit_started and not known_refusal)
        ):
            self.outcome_unknown = True
            return
        if (
            not isinstance(error, Exception)
            or getattr(upload, "needs_discard", True) is False
        ):
            return
        discard, generation = cleanup
        try:
            discard()
        except KernelWriteError as cleanup_error:
            if cleanup_error.outcome_unknown:
                self.outcome_unknown = True
            if (
                cleanup_error.receipt.get("code")
                != "publication_state_conflict"
            ):
                _LOG.warning(
                    "Could not discard C115 source upload %s", generation
                )
