"""Read the Template and refusal for a Ticket status transition."""

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    carriers.header.ticket_transitions__pub import ticket_transition  # fmt: skip


def ticket_template(selected, status, project_statuses):
    return ticket_transition(
        selected["header_json"], selected["status"], status, project_statuses
    )
