import pytest

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS__tests.test_create_update_atom import (
    SPEC,
    _database,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS__tests.test_create_update_atom import (
    project as project,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CREATE_UPDATE_ATOM.create_update_atom__pub import (
    create_update_atom,
)


def test_exact_draft_edit_renames_carrier_and_moves_companion(project):
    reader, writer = project
    database = _database([])
    created = create_update_atom(
        reader, writer, database, header=SPEC, summary="First"
    )
    old = reader.root / created["path"]
    attachment = old.with_suffix("") / "notes.txt"
    attachment.parent.mkdir()
    attachment.write_text("User attachment")

    saved = create_update_atom(
        reader,
        writer,
        database,
        atom_id=created["ref_id"],
        edit=True,
        expected_updated_at=created["updated_at"],
        summary="Renamed",
    )

    assert saved["ref_id"] == created["ref_id"]
    assert saved["updated_at"] != created["updated_at"]
    assert saved["filename"].endswith("--renamed.md")
    assert not old.exists()
    path = reader.root / saved["path"]
    assert (
        path.with_suffix("") / attachment.name
    ).read_text() == "User attachment"
    assert "relations" not in saved["header"]
    same = create_update_atom(
        reader, writer, database, atom_id=saved["ref_id"], edit=True
    )
    assert same == saved


def test_draft_edit_rejects_stale_or_non_draft_selector(project):
    reader, writer = project
    database = _database([])
    created = create_update_atom(
        reader, writer, database, header=SPEC, summary="Current draft"
    )
    with pytest.raises(ValueError, match="changed after it was read"):
        create_update_atom(
            reader,
            writer,
            database,
            atom_id=created["ref_id"],
            edit=True,
            expected_updated_at="stale",
            summary="Blocked edit",
        )
    with pytest.raises(ValueError, match="exact ID@Version-draft"):
        create_update_atom(
            reader, writer, database, atom_id=created["atom_id"], edit=True
        )
    assert reader.read(created["path"]).content == created["content"]
