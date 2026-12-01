import pytest

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CREATE_UPDATE_ATOM.create_update_atom__pub import (
    create_update_atom,
)

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS__tests.test_create_update_atom import (
    SPEC,
    TICKET,
    _database,
    project as project,
    _seed,
    CONTROL,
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
    with pytest.raises(ValueError, match="exact Draft or Ticket Asset"):
        create_update_atom(
            reader, writer, database, atom_id=created["atom_id"], edit=True
        )
    assert reader.read(created["path"]).content == created["content"]


def test_exact_current_ticket_asset_body_edit_preserves_revision(project):
    reader, writer = project
    database = _database([], status="active")
    asset = _seed(
        writer,
        CONTROL / "__TICKETS/ASSETS/AN-T-1-WORK_LOG--notes.md",
        "AN-T-1",
        1,
        "active",
        "Notes",
        {**TICKET, "context": {"template": "work_log"}},
    )
    before = reader.read(asset)
    edited = create_update_atom(
        reader,
        writer,
        database,
        atom_id="AN-T-1@1",
        edit=True,
        content=before.content + "\n## Work\n\nAn in-place edit.\n",
    )
    assert edited["ref_id"] == "AN-T-1@1" and edited["status"] == "active"
    assert reader.root / edited["path"] == asset
    assert reader.read(asset).content == edited["content"]
    with pytest.raises(ValueError, match="changed after it was read"):
        create_update_atom(
            reader,
            writer,
            database,
            atom_id="AN-T-1@1",
            edit=True,
            expected_updated_at="2026-01-01T00:00:00+00:00",
            content=before.content,
        )
