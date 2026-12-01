"""Publish lifecycle effects from the Backend before reporting completion."""

import logging
from pathlib import PurePosixPath

_LOG = logging.getLogger(__name__)
_DIRECTORY_EVIDENCE = {
    "directory",
    "directory created",
    "directory absent after removal",
}


def _scope(effects):
    events = []
    for effect in effects:
        if not isinstance(effect, dict):
            return None
        operation, target = effect.get("operation"), effect.get("target")
        if (
            operation not in ("create", "modify", "remove")
            or effect.get("state") != "known"
            or not isinstance(target, str)
            or not target
        ):
            return None
        path = PurePosixPath(target)
        if (
            path.is_absolute()
            or ".." in path.parts
            or path.as_posix() != target
        ):
            return None
        if effect.get("evidence") in _DIRECTORY_EVIDENCE:
            continue
        events.append(
            {
                "operation": "update" if operation == "modify" else operation,
                "old_path": target if operation == "remove" else None,
                "new_path": None if operation == "remove" else target,
            }
        )
    return events


def complete_lifecycle(client, outcome):
    with client._interface_lock:
        publication = "not_required"
        if outcome is not None and outcome.get("effects"):
            publication = "failed"
            try:
                events = _scope(outcome["effects"])
                client._publish_watched_atoms(
                    events or [], full=events is None
                )
                publication = "published"
            except Exception:  # noqa: BLE001 - report all refresh failures
                _LOG.exception("Lifecycle Atom publication failed")
        return client.write_request(
            "complete_lifecycle",
            {"outcome": outcome, "publication": publication},
        )
