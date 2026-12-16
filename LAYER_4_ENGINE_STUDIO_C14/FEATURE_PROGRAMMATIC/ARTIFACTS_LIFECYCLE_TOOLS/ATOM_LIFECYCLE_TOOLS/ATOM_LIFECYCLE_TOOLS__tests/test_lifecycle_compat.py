import pytest

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.lifecycle_compat import (
    CHANGE,
    CREATE,
    compatibility_receipt,
    translate,
)


def test_existing_form_creates_a_native_draft():
    command, arguments = translate(
        "atom_lifecycle_create_draft",
        {
            "newAtom": {
                "template": "task",
                "container": {"component": "C00"},
                "body": "Content",
            }
        },
    )
    assert command == CREATE
    assert arguments == {
        "header": {
            "atom_family": "TKT",
            "context": {"template": "task"},
            "container": {"component": "C00"},
        },
        "content": "Content",
    }


def test_existing_editor_preserves_exact_selector_and_relation_removal():
    command, arguments = translate(
        "atom_lifecycle_update",
        {
            "target": {"ref_id": "AN-S-9@4-draft", "version": 4},
            "changes": {
                "removeRelations": [{"type": "SERVES", "ref_id": "AN-S-4"}]
            },
            "expectedUpdatedAt": "initial",
        },
    )
    assert command == CREATE
    assert arguments == {
        "atom_id": "AN-S-9@4-draft",
        "edit": True,
        "expected_updated_at": "initial",
        "remove_relations": [{"type": "SERVES", "ref_id": "AN-S-4"}],
    }
    receipt = {"ref_id": "AN-S-9@4-draft", "updated_at": "verified"}
    assert compatibility_receipt(
        "atom_lifecycle_update", command, arguments, receipt
    ) == {
        "status": "completed",
        "artifact": receipt,
    }


@pytest.mark.parametrize("reference", ["AN-T-4@2-draft", "AN-S-4@2-draft"])
def test_promotion_requires_explicit_destination(reference):
    with pytest.raises(ValueError, match="A target Status is required"):
        translate(
            "atom_lifecycle_promote_draft", {"target": {"ref_id": reference}}
        )


@pytest.mark.parametrize("status", ["in_work", "backlog", "ready"])
def test_promotion_preserves_explicit_destination(status):
    assert translate(
        "atom_lifecycle_promote_draft",
        {
            "target": {"ref_id": "AN-T-4@2-draft", "version": 2},
            "targetStatus": status,
        },
    ) == (CHANGE, {"atom_id": "AN-T-4@2-draft", "target_status": status})


def test_archive_selects_archived_destination():
    assert translate(
        "atom_lifecycle_archive", {"target": {"ref_id": "AN-S-4@2"}}
    ) == (CHANGE, {"atom_id": "AN-S-4@2", "target_status": "archived"})
