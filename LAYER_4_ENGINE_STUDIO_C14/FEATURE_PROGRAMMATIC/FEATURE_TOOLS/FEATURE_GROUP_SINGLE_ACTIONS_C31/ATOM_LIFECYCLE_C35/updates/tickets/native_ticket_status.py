"""Select and execute native Ticket status changes."""

from .....ADAPTERS_C30.carriers.header.header__shared import (
    COMPLETE_DIRECTORY,
    CURRENT_STATUSES,
)
from .....ADAPTERS_C30.carriers.header.ticket_transitions__pub import (
    ticket_status_domain,
)
from .....ADAPTERS_C30.sources.inventory.inventory__shared import (
    revalidate_native,
)

from ...common import InputError, SourceChanged, result
from ...effects import _project_write_lock
from ..native_update_selection import _branch, _descendants, _select_ticket
from .native_ticket_actions__shared import apply_actions
from .native_ticket_policy import ticket_template


def _destination(v):
    path, selected = v["path"], v["selected"]
    branch = _branch(
        v["selection"], path, selected["status"], selected, v["current_rows"]
    )
    status = v["status"]
    return (
        branch
        / (
            ""
            if status in {"active", "in_queue"}
            else COMPLETE_DIRECTORY
            if status == "complete"
            else status
        )
        / path.name
    )


def _promote(v, destination):
    try:
        capture = revalidate_native(
            v["selection"], v["previous_capture"]
        )
    except (OSError, RuntimeError, ValueError) as error:
        raise SourceChanged("Native carrier capture changed.") from error
    if capture.errors:
        raise SourceChanged("Native carrier capture is incomplete.")
    return v["promote_ticket_tree"](
        v["selection"],
        v["selected"],
        destination,
        v["status"],
        v["current_rows"],
        capture,
        v["check_definition"],
    )


_DESCENDANT_KEYS = (
    "id",
    "version",
    "status",
    "source_path",
    "_source_sha256",
    "header_json",
)


def _plan(v, capture):
    selected, current_rows, move_tree = (
        v["selected"],
        v["current_rows"],
        v["move_tree"],
    )
    planned = (
        _descendants(current_rows, selected["id"]) if move_tree else []
    )
    fresh = (
        _descendants(capture.atoms, selected["id"]) if move_tree else []
    )
    if len(planned) != len(fresh) or any(
        any(before.get(key) != after.get(key) for key in _DESCENDANT_KEYS)
        for before, after in zip(planned, fresh, strict=False)
    ):
        raise SourceChanged(
            "Ticket descendants changed after selection."
        )
    if (
        move_tree
        and selected["status"] in ("done", "canceled")
        and not v["terminal"]
        and v["status"] != "in_queue"
        and any(row["status"] != v["status"] for row in planned)
    ):
        raise InputError(
            "target",
            "Reopening requires changing contained Ticket statuses; "
            "this operation is unsupported.",
        )
    actions = [
        row
        for row in planned
        if v["terminal"]
        and row["status"] not in ("done", "canceled", "resolved", "complete")
    ]
    actions.append(selected)
    return actions


def _apply(v):
    raw, bounds, tree, capture = v["read_ticket"](
        v["selection"],
        v["target"],
        v["selected"],
        v["digest"],
        v["path"],
        close_tree=v["move_tree"],
        placement=True,
        previous_capture=v["previous_capture"],
    )
    v.update(actions=_plan(v, capture), raw=raw, bounds=bounds, tree=tree)
    return apply_actions(v)


def _locked(v):
    destination = _destination(v)
    path = v["path"]
    if destination != path and (
        destination.exists()
        or destination.is_symlink()
        or (
            v["move_tree"]
            and (
                destination.with_suffix("").exists()
                or destination.with_suffix("").is_symlink()
            )
        )
    ):
        return result(
            errors=[
                {
                    "code": "destination_exists",
                    "message": "Ticket destination already exists.",
                }
            ]
        )
    if (
        v["move_tree"]
        and v["selected"]["status"] == "backlog"
        and v["status"] == "in_queue"
    ):
        return _promote(v, destination)
    return _apply(v)


def _ticket_template(selected, status, project_statuses):
    template, issue = ticket_template(
        selected, status, project_statuses
    )
    if issue is not None:
        raise InputError("targetStatus", issue)
    return template


def _requested_status(value, allowed):
    if not isinstance(value, str) or value.casefold() not in allowed:
        raise InputError(
            "targetStatus",
            "Supply a Current Ticket Status.",
            allowed_values=allowed,
        )
    return value.casefold()


def change_status(v, *, read_ticket, move_ticket, promote_ticket_tree):
    params, selection = v["params"], v["selection"]
    if not isinstance(params, dict) or set(params) != {
        "target",
        "targetStatus",
    }:
        raise InputError(
            "target", "Supply one target and target Status."
        )
    domains = getattr(v["previous_capture"], "status_domains", None)
    allowed = ticket_status_domain(domains)
    status = _requested_status(params["targetStatus"], allowed)
    target = params["target"]
    selected, digest, path = _select_ticket(
        selection, target, v["current_rows"]
    )
    template = _ticket_template(
        selected, status, allowed - CURRENT_STATUSES["T"]
    )
    move_tree = template in ("task", "epic")
    terminal = move_tree and status in ("done", "canceled")
    v.update(
        read_ticket=read_ticket,
        move_ticket=move_ticket,
        promote_ticket_tree=promote_ticket_tree,
        domains=domains,
        status=status,
        target=target,
        selected=selected,
        digest=digest,
        path=path,
        move_tree=move_tree,
        terminal=terminal,
        recorded=[],
    )
    with _project_write_lock(selection.root):
        return _locked(v)
