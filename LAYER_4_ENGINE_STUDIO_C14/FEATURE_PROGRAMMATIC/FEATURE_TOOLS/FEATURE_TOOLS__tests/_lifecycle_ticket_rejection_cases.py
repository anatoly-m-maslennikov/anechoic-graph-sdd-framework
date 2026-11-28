"""Ticket route rejection case construction."""

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ATOM_LIFECYCLE.ATOM_LIFECYCLE__shared import (
    archive_spec_draft,
    change_spec_status,
    change_ticket_status,
    create_draft,
    direct_update,
    promote_draft,
)


class TicketRejectionCases:
    def _ticket_calls(self, template, situation, target):
        calls = [
            (
                change_spec_status,
                {"target": target, "targetStatus": "active"},
            ),
            (archive_spec_draft, {"target": target}),
        ]
        if situation != "current":
            calls.append(
                (
                    change_ticket_status,
                    {"target": target, "targetStatus": "done"},
                )
            )
        if situation in ("draft", "archived") or (
            situation == "current" and template not in ("task", "epic")
        ):
            calls.append((create_draft, {"sourceCurrent": target}))
        return self._remaining_ticket_calls(calls, template, situation, target)

    def _remaining_ticket_calls(self, calls, template, situation, target):
        if situation in ("new", "archived") or template in (
            "task",
            "epic",
            "problem",
            "question",
            "code_spec_mismatch",
            "opportunity",
        ):
            calls.append(
                (
                    direct_update,
                    {
                        "target": target,
                        "changes": {"body": "\n## Summary\n\nExample\n"},
                    },
                )
            )
        if situation != "draft" or template not in (
            "task",
            "epic",
        ):
            calls.append(
                (
                    promote_draft,
                    {
                        "target": target,
                        "targetStatus": "backlog",
                    },
                )
            )
        return calls
