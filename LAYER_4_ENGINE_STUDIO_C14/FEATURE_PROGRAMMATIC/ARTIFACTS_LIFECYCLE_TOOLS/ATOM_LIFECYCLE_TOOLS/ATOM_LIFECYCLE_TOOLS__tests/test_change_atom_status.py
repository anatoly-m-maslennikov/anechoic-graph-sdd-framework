from pathlib import Path

import pytest

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_READER.atom_file_reader__pub import (
    AtomFileReader,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.atom_file_writer__pub import (
    AtomFileWriter,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CHANGE_ATOM_STATUS.change_atom_status__pub import (
    change_atom_status,
)
from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.database_reader__pub import (
    DatabaseReader,
)


TIME = "2026-11-30T23:00:00+00:00"
SPEC = {"atom_family": "SPEC", "tier": 2, "context": {"lens": "DES/DOM"}}
EPIC = {"atom_family": "TKT", "priority": 2, "context": {"template": "epic"}}
TASK = {"atom_family": "TKT", "priority": 2, "context": {"template": "task"}}
COMPONENT = Path(".anechoic_test", "APP_C1")


@pytest.fixture
def project(tmp_path):
    reader = AtomFileReader(tmp_path, "AN")
    writer = AtomFileWriter(tmp_path, ".anechoic_test")
    database = DatabaseReader(lambda *_: lambda *_: None, lambda _: COMPONENT)
    return reader, writer, database


def seed(
    project,
    atom_id,
    number,
    status,
    title,
    fields=SPEC,
    *,
    owner=None,
    replaces=(),
):
    reader, writer, _ = project
    header = {
        **fields,
        "atom_id": atom_id,
        "container": {"atom": owner[0]} if owner else {"component": "C1"},
        "state": {"status": status, "version": number, "updated_at": TIME},
    }
    if replaces:
        header["relations"] = {"IS_REPLACEMENT_FOR": list(replaces)}
    directory, context = (
        (owner[1].with_suffix(""), owner[2]["context"])
        if owner
        else (reader.root / COMPONENT, None)
    )
    path = writer.destination(header, title, directory, context)
    return writer.create(path, header, f"## Summary\n\n{title}\n\nContent.\n")


def _change(project, atom_id, target, **args):
    return change_atom_status(
        *project, atom_id=atom_id, target_status=target, **args
    )


def test_spec_ready_then_active_replaces_only_on_activation(project):
    reader, _, _ = project
    active = seed(project, "AN-S-1", 1, "active", "Topic")
    stale_ready = seed(project, "AN-S-1", 2, "ready", "Topic")
    draft = seed(
        project, "AN-S-1", 3, "draft", "Topic", replaces=("AN-S-1@2",)
    )
    original_content = reader.read(draft).content
    ready = _change(project, "AN-S-1", "ready", version=3)
    assert [effect["ref_id"] for effect in ready["effects"]] == [
        "AN-S-1@3",
        "AN-S-1@2",
    ]
    assert active.exists() and not draft.exists()
    assert reader.read(stale_ready).header["state"]["version"] == 3

    result = _change(project, "AN-S-1@3", "active")
    assert result["saved"]["ref_id"] == "AN-S-1@3"
    assert result["saved"]["updated_at"] == TIME
    assert result["saved"]["content"] == original_content
    assert result["effects"][1]["status"] == "archived"
    assert result["effects"][1]["from_ref"] == "AN-S-1@1"
    assert reader.read(active).header["state"]["version"] == 3


def test_activation_archives_exact_draft_and_same_id_active(project):
    seed(project, "AN-S-1", 1, "active", "Topic")
    seed(project, "AN-S-1", 2, "draft", "Early draft")
    seed(project, "AN-S-1", 3, "draft", "Topic", replaces=("AN-S-1@2-draft",))
    result = _change(project, "AN-S-1@3-draft", "active")
    assert result["saved"]["ref_id"] == "AN-S-1@3"
    assert {effect["from_ref"] for effect in result["effects"][1:]} == {
        "AN-S-1@1",
        "AN-S-1@2-draft",
    }


def test_inherited_archived_summary_keeps_current_identity(project):
    seed(project, "AN-S-1", 1, "active", "Topic")
    seed(project, "AN-S-90", 4, "archived", "Historical subject")
    seed(project, "AN-S-1", 2, "draft", "Topic", replaces=("AN-S-90@4",))
    result = _change(project, "AN-S-1@2-draft", "active")
    assert result["saved"]["ref_id"] == "AN-S-1@2"


def test_exact_current_predecessor_skips_same_version_draft(project):
    reader, _, _ = project
    seed(project, "AN-S-1", 2, "active", "Topic")
    draft = seed(project, "AN-S-1", 2, "draft", "Separate draft")
    seed(project, "AN-S-1", 3, "draft", "Topic", replaces=("AN-S-1@2",))

    result = _change(project, "AN-S-1@3-draft", "active")

    assert result["saved"]["ref_id"] == "AN-S-1@3"
    assert result["effects"][1]["from_ref"] == "AN-S-1@2"
    assert result["effects"][1]["status"] == "archived"
    assert reader.read(draft).header["state"]["status"] == "draft"
    assert len(result["effects"]) == 2


@pytest.mark.parametrize("target", ["in_queue", "active"])
def test_ticket_replacement_at_first_publication(project, target):
    reader, _, _ = project
    seed(project, "AN-T-1", 1, "active", "Task", TASK)
    seed(project, "AN-T-1", 2, "draft", "Task", TASK)
    result = _change(project, "AN-T-1@2-draft", target)
    assert result["saved"]["status"] == target
    assert result["effects"][1]["status"] == "archived"
    assert result["effects"][1]["from_ref"] == "AN-T-1@1"
    path = reader.root / result["saved"]["path"]
    assert path.parent.name == (
        "in_queue" if target == "in_queue" else "TASKS"
    )
    if target == "in_queue":
        advanced = _change(project, "AN-T-1", "active")
        assert len(advanced["effects"]) == 1
        assert advanced["saved"]["ref_id"] == "AN-T-1@2"


def test_archive_retry_uses_free_version_even_with_different_filename(project):
    seed(project, "AN-S-1", 1, "draft", "Topic")
    seed(project, "AN-S-1", 1, "archived", "Topic")
    seed(project, "AN-S-1", 2, "archived", "Different Summary")
    result = _change(project, "AN-S-1@1-draft", "archived")
    assert result["saved"]["from_ref"] == "AN-S-1@1-draft"
    assert result["saved"]["ref_id"] == "AN-S-1@3"
    assert result["saved"]["updated_at"] == TIME


def test_epic_rejects_archive_then_cancels_unfinished_descendants(project):
    reader, _, _ = project
    epic = seed(project, "AN-T-1", 1, "active", "Epic", EPIC)
    owner = ("AN-T-1", epic, EPIC)
    sub_epic = seed(
        project, "AN-T-2", 1, "active", "Child epic", EPIC, owner=owner
    )
    fresh = seed(
        project,
        "AN-T-3",
        1,
        "draft",
        "Draft-only child",
        TASK,
        owner=("AN-T-2", sub_epic, EPIC),
    )
    completed = seed(
        project, "AN-T-4", 1, "done", "Completed", TASK, owner=owner
    )
    attachment = epic.with_suffix("") / "notes.bin"
    attachment.write_bytes(b"User data")
    with pytest.raises(ValueError, match="nonterminal descendant"):
        _change(project, "AN-T-1", "archived")
    assert all(
        path.exists()
        for path in (epic, sub_epic, fresh, completed, attachment)
    )

    result = _change(project, "AN-T-1", "done")
    states = {
        effect["atom_id"]: effect["status"]
        for effect in result["effects"]
        if "atom_id" in effect
    }
    assert states == {
        "AN-T-1": "done",
        "AN-T-2": "canceled",
        "AN-T-3": "canceled",
        "AN-T-4": "done",
    }
    saved_epic = reader.root / result["saved"]["path"]
    assert (
        saved_epic.with_suffix("") / "notes.bin"
    ).read_bytes() == b"User data"
    reopened = _change(project, "AN-T-1", "active")
    assert all(effect["kind"] != "canceled" for effect in reopened["effects"])


def test_renamed_epic_transfers_children_and_rebinds_direct_containers(
    project,
):
    epic = seed(project, "AN-T-1", 1, "active", "Old Epic", EPIC)
    child = seed(
        project,
        "AN-T-2",
        1,
        "active",
        "Child",
        TASK,
        owner=("AN-T-1", epic, EPIC),
    )
    seed(
        project,
        "AN-T-3",
        1,
        "active",
        "Grandchild",
        TASK,
        owner=("AN-T-2", child, TASK),
    )
    seed(
        project, "AN-T-1", 2, "draft", "New Epic", EPIC, replaces=("AN-T-1@1",)
    )
    result = _change(project, "AN-T-1@2-draft", "active")
    assert result["saved"]["ref_id"] == "AN-T-4@1"
    moved = {effect["atom_id"]: effect for effect in result["effects"]}
    assert moved["AN-T-2"]["header"]["container"] == {"atom": "AN-T-4"}
    assert moved["AN-T-3"]["header"]["container"] == {"atom": "AN-T-2"}
    assert Path(moved["AN-T-2"]["path"]).is_relative_to(
        Path(result["saved"]["path"]).with_suffix("")
    )
    assert not child.exists()


def test_malformed_filename_fails_without_moving_draft(project):
    draft = seed(project, "AN-S-1", 1, "draft", "Topic")
    wrong = draft.with_name(draft.name.replace("--topic", "--different"))
    draft.rename(wrong)
    with pytest.raises(ValueError, match="Filename disagrees"):
        _change(project, "AN-S-1@1-draft", "ready")
    assert wrong.exists()


def test_failed_readback_rolls_back_archive_and_publication(
    project, monkeypatch
):
    reader, _, _ = project
    active = seed(project, "AN-S-1", 1, "active", "Topic")
    draft = seed(project, "AN-S-1", 2, "draft", "Topic")
    original_read = reader.read
    old_raw, draft_raw = active.read_bytes(), draft.read_bytes()

    def fail_on_published(path, **args):
        if (
            not args
            and Path(path) == active
            and Path(path).read_bytes() != old_raw
        ):
            raise ValueError("Injected readback failure")
        return original_read(path, **args)

    monkeypatch.setattr(reader, "read", fail_on_published)
    with pytest.raises(ValueError, match="Injected readback failure"):
        _change(project, "AN-S-1@2-draft", "active")
    assert active.read_bytes() == old_raw
    assert draft.read_bytes() == draft_raw
    assert not list((reader.root / COMPONENT / "09_archived").glob("*.md"))


def test_promotion_refuses_duplicate_exact_predecessor_without_effects(
    project,
):
    original = seed(project, "AN-T-9", 1, "archived", "Original", TASK)
    duplicate = seed(project, "AN-T-9", 1, "archived", "Duplicate", TASK)
    draft = seed(
        project,
        "AN-T-10",
        1,
        "draft",
        "Revision",
        TASK,
        replaces=("AN-T-9@1",),
    )
    paths = original, duplicate, draft
    before = [path.read_bytes() for path in paths]
    with pytest.raises(ValueError, match="Ambiguous"):
        _change(project, "AN-T-10@1-draft", "in_queue")
    assert [path.read_bytes() for path in paths] == before
