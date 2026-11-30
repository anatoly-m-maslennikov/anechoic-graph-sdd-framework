"""Read-only Ticket status policy for lifecycle tools and projections."""

from .native_carrier_filename import native_ticket_asset
from .native_carrier_header__pub import native_header_view
from .native_status_domains import CURRENT_STATUSES


def ticket_status_domain(domains):
    available = domains["T"] if domains is not None else CURRENT_STATUSES["T"]
    return set(available) - {"active", "draft", "archived"}


def _current_transition_supported(
    previous, status, terminals, project_statuses
):
    work = {"in_queue", "active"} | project_statuses
    return (
        previous == "backlog"
        and status in {"in_queue"} | project_statuses
        or previous in work
        and status in terminals | project_statuses
        or previous in {"active"} | project_statuses
        and status == "in_queue"
    )


def ticket_transition(metadata, previous, status, project_statuses):
    """Return the Ticket Template and the first applicable refusal."""
    context = native_header_view(metadata).get("context", {})
    template = context.get("template")
    detached_asset = native_ticket_asset(
        template
    ) and "component" in context.get("container", {})
    if status == "complete":
        if not detached_asset:
            return template, "Only a standalone Ticket Asset can be completed."
        if previous not in {"in_queue"} | project_statuses:
            return template, "Only an In Queue Asset can be completed."
    if "atom_family" in metadata:
        if template in {
            "problem",
            "question",
            "code_spec_mismatch",
            "opportunity",
        }:
            terminals = {"resolved", "canceled"}
        elif template in {"task", "epic"}:
            terminals = {"done", "canceled"}
        else:
            return template, None
        if not _current_transition_supported(
            previous, status, terminals, project_statuses
        ):
            return (
                template,
                "Ticket Status transition is not supported for its Template.",
            )
    return template, None


def ticket_status_options(metadata, domains=None):
    """List candidate Current Status moves under the same policy as a write."""
    current = native_header_view(metadata)["state"]["status"]
    allowed = ticket_status_domain(domains)
    project_statuses = allowed - CURRENT_STATUSES["T"]
    return [
        status
        for status in sorted(
            allowed - {current}, key=lambda value: (value == "canceled", value)
        )
        if ticket_transition(metadata, current, status, project_statuses)[1]
        is None
    ]
