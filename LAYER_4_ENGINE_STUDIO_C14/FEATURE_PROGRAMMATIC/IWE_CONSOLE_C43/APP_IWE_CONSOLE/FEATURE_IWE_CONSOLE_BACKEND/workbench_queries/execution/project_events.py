"""Forward queued Project notifications to their database owner."""

from dataclasses import replace
import logging
import os
from pathlib import PurePosixPath
import threading
from uuid import uuid4

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    rebind_native_selection,
    resolve_native_project,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.header.header__shared import (
    project_goal_filename,
)
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    excluded_source_path,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)

_LOG = logging.getLogger(__name__)
_POLL_SECONDS = 0.1


def resolve_changed_project(selection, model):
    current = resolve_native_project(
        selection.root,
        selection.control_relative,
        validate_manifest=model.validate_manifest,
        require_atom_state=model.requires_atom_state,
        require_atom_header=model.requires_atom_header,
        require_manifest_summary=model.declares_summary("Project Manifest"),
    )
    if (
        current.project_name != selection.project_name
        or current.project_prefix != selection.project_prefix
        or current.manifest_ref.partition("@")[0]
        != selection.manifest_ref.partition("@")[0]
    ):
        raise ValueError("Project identity changed. Restart required.")
    return replace(
        rebind_native_selection(
            current, selection.instance_id, host_root=selection.host_root
        ),
        structure_snapshot=selection.structure_snapshot,
    )


def manifest_updated(selection, batch):
    path = selection.manifest_path.relative_to(selection.root).as_posix()
    return any(
        path in (row.get("old_path"), row.get("new_path")) for row in batch
    )


def partition_source_events(selection, batch):
    control = PurePosixPath(selection.control_relative)
    generated = control / "000_ANECHOIC_framework"
    manifest = selection.manifest_path.relative_to(selection.root).as_posix()
    snapshot = selection.structure_snapshot
    snapshot = (
        snapshot.relative_to(selection.root).as_posix() if snapshot else None
    )
    atoms, realization = [], []
    for event in batch:
        paths = [
            PurePosixPath(path)
            for path in (event.get("old_path"), event.get("new_path"))
            if path is not None
        ]
        if any(
            (
                path.is_relative_to(control)
                and not path.is_relative_to(generated)
            )
            or path.as_posix() == manifest
            or (len(path.parts) == 1 and project_goal_filename(path.name))
            for path in paths
        ):
            atoms.append(event)
        if any(
            path.as_posix() in (snapshot, manifest)
            or (
                not path.is_relative_to(control)
                and not excluded_source_path(path.as_posix())
                and not any(
                    part in (".ssh", ".aws", ".gnupg", ".env")
                    or part.startswith(".env.")
                    or part.endswith(".env")
                    for part in path.parts
                )
            )
            for path in paths
        ):
            realization.append(event)
    return atoms, realization


def _send_events(
    client,
    stopped,
    batch,
    *,
    atom_source=False,
    reconcile=False,
    coverage_lost=False,
):
    watcher = (
        {"watcher_batch_id": str(uuid4())} if atom_source and batch else {}
    )
    if not client.available or stopped.is_set():
        return False
    try:
        if atom_source:
            client.source_events(
                batch,
                atom_source=True,
                reconcile=reconcile,
                coverage_lost=coverage_lost,
                **watcher,
            )
        else:
            client.source_events(batch)
        return True
    except (ValueError, OSError, WorkbenchUnavailableError) as error:
        client.mark_source_coverage_failed()
        _LOG.warning(
            "Project source update failed: %s; owner_pid=%s stopping=%s",
            error,
            os.getpid(),
            stopped.is_set(),
        )
    return False


def relay_source_events(client, watcher, *, journal, stopped=None):
    stopped = stopped or threading.Event()

    def relay():
        if stopped.is_set():
            return
        try:
            client.complete_startup_archive()
        except WorkbenchUnavailableError as error:
            client.mark_source_coverage_failed()
            _LOG.warning("Archive source publication failed: %s", error)
            return
        while client.available and not stopped.is_set():
            if stopped.wait(_POLL_SECONDS):
                break
            if getattr(client, "typed_publication", False):
                try:
                    client.publish_pending_atoms()
                except WorkbenchUnavailableError as error:
                    client.mark_source_coverage_failed()
                    _LOG.warning("Atom source publication failed: %s", error)
                    break
            elif journal:
                if not _send_events(client, stopped, []):
                    break

    thread = threading.Thread(
        target=relay, name="project-source-events", daemon=True
    )
    thread.start()
    return stopped, thread
