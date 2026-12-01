import pytest

from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.formal_operations._package__shared import (
    validate_lifecycle_candidate,
)


@pytest.mark.parametrize(
    "template",
    [
        "task",
        "epic",
        "problem",
        "analysis_report",
        "work_report",
        "work_log",
        "spec_proposal",
    ],
)
def test_inherited_ticket_template_compatibility(template):
    assert _validate_ticket(template) == {"valid": True}


def test_new_ticket_template_requires_model_admission():
    with pytest.raises(ValueError, match="missing in the admitted Model"):
        _validate_ticket("release_report")

    declaration = (
        "Model//Ticket//Release Report.Header.Context.Template",
        {"arguments": {"allowed_values": ["release_report"]}},
    )
    assert _validate_ticket("release_report", declaration) == {"valid": True}


def _validate_ticket(template, *subtypes):
    model = {
        "bindings": {
            "declarations": [
                (
                    "Model//Ticket.Header.Context.Template",
                    {"arguments": {"value_format": "str"}},
                ),
                *subtypes,
            ],
            "endpoints": {},
        },
    }
    header = {
        "atom_family": "TKT",
        "atom_id": "AN-T-1",
        "context": {"template": template},
        "container": {"component": "C00"},
        "priority": 2,
        "state": {
            "status": "draft",
            "version": 1,
            "updated_at": "2026-12-01T00:00:00+00:00",
        },
    }
    return validate_lifecycle_candidate(
        model, header, "## Summary\n\nA Ticket"
    )
