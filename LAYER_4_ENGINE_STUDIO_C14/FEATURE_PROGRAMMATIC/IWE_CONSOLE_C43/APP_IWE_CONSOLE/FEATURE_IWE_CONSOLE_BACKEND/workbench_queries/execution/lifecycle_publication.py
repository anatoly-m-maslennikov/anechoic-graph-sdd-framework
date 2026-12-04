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
        publication, _ = _publish_effects(client, outcome)
        return client.write_request(
            "complete_lifecycle",
            {"outcome": outcome, "publication": publication},
        )


def _publish_effects(client, outcome):
    if outcome is None or not outcome.get("effects"):
        return "not_required", None
    try:
        events = _scope(outcome["effects"])
        publish = (
            client.publish_pending_atoms
            if getattr(client, "typed_publication", False)
            else client._publish_watched_atoms
        )
        receipt = publish(events or [], full=events is None)
        if vars(client).get("_query_owner") is not None:
            client._refresh_query_generation()
    except Exception as error:  # noqa: BLE001 - preserve the source outcome
        _LOG.exception("Lifecycle Atom publication failed")
        cause = error
        while cause is not None:
            if fault := getattr(cause, "receipt", None):
                return "failed", fault
            cause = cause.__cause__
        return "failed", {"message": str(error)}
    return "published", receipt


def complete_direct_lifecycle(client, reply, effects):
    """Add the C45 publication receipt to the C111 file-effect outcome."""
    state, receipt = _publish_effects(client, {"effects": effects})
    value = reply.get("result", {}).get("value")
    if value is None:
        if not effects:
            return reply
        fault = reply["error"]
        value = {
            "status": "failed",
            "errors": [{"code": fault["code"], "message": fault["message"]}],
        }
        reply = {"result": {"value": value, "text": None}}

    publication = {**value.get("publication", {}), "state": state}
    if receipt:
        publication.update(receipt)
    value["publication"] = publication
    if effects:
        value["effects"] = effects
    if state == "failed":
        value["status"] = "failed"
        value.setdefault("errors", []).append(
            {
                "code": "projection_refresh_failed",
                "message": "Atom file effects occurred. C45 publication is pending.",
            }
        )
    return reply
