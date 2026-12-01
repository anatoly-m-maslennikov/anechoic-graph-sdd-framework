"""Forward queued Project notifications to their database owner."""

from dataclasses import replace
import logging
import threading

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    rebind_native_selection,
    resolve_native_project,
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


def _send_events(
    client, stopped, batch, *, atom_source=False, reconcile=False
):
    first_attempt = True
    while client.available and not stopped.is_set():
        try:
            if atom_source:
                client.source_events(
                    batch, atom_source=True, reconcile=reconcile
                )
            else:
                client.source_events(batch)
            return True
        except ValueError as error:
            _LOG.warning("Project source update refused: %s", error)
            return False
        except (OSError, WorkbenchUnavailableError) as error:
            if first_attempt:
                _LOG.warning(
                    "Project source event relay will retry: %s", error
                )
                first_attempt = False
            stopped.wait(_POLL_SECONDS)
    return False


def relay_source_events(client, watcher, *, journal):
    stopped = threading.Event()

    def relay():
        client.complete_startup_archive()
        while client.available and not stopped.is_set():
            batch = watcher.changes(timeout=_POLL_SECONDS)
            if batch or journal:
                _send_events(client, stopped, batch)

    thread = threading.Thread(
        target=relay, name="project-source-events", daemon=True
    )
    thread.start()
    return stopped, thread
