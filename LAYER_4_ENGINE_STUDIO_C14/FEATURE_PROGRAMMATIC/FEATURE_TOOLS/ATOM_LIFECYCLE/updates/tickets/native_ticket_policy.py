"""Translate Ticket status policy refusals into lifecycle input errors."""

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    carriers.header.ticket_transitions__pub import ticket_transition  # fmt: skip

from .. import native_update__shared as owner


def _ticket_template(selected, status, project_statuses):
    template, issue = ticket_transition(
        selected["header_json"], selected["status"], status, project_statuses
    )
    if issue is not None:
        raise owner.InputError("targetStatus", issue)
    return template


def _requested_status(value, allowed):
    if not isinstance(value, str) or value.casefold() not in allowed:
        raise owner.InputError(
            "targetStatus",
            "Supply a Current Ticket Status.",
            allowed_values=allowed,
        )
    return value.casefold()
