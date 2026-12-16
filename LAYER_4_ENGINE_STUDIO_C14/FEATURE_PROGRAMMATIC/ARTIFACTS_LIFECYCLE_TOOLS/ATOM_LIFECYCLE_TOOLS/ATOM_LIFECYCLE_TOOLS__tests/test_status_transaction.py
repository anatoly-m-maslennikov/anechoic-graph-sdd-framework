import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import pytest

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.atom_file_writer__pub import (
    AtomFileWriter,
    FileChange,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.project_mount_grant import (
    ProjectWriteDenied,
    ProjectWriteGrant,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.transaction import (
    TRANSACTION,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER import (
    transaction,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS__tests.test_change_atom_status import (
    _change,
    COMPONENT,
    EPIC,
    project as project,
    seed,
    TASK,
)


@pytest.mark.parametrize("project_grant", [False, True])
def test_interrupted_transaction_restores_sources_on_next_guard(
    tmp_path, project_grant
):
    source = tmp_path / "source"
    target = tmp_path / "target"
    source.write_bytes(b"Origin")
    code = """
import os
from pathlib import Path
import sys
from unittest.mock import patch
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.atom_file_writer__pub import AtomFileWriter, FileChange
root = Path(sys.argv[1])
writer = AtomFileWriter(root)
with writer.guard():
    with writer.changes([FileChange(root / 'source', root / 'target')]):
        os._exit(21)
"""
    source_root = next(
        part
        for part in Path(__file__).resolve().parents
        if part.name == "LAYER_4_ENGINE_STUDIO_C14"
    )
    exited = subprocess.run(
        [sys.executable, "-B", "-c", code, str(tmp_path)],
        env={
            **os.environ,
            "PYTHONPATH": str(source_root),
            "PYTHONDONTWRITEBYTECODE": "1",
        },
        check=False,
    )
    assert exited.returncode == 21
    assert not source.exists() and target.read_bytes() == b"Origin"
    grant = (
        ProjectWriteGrant(
            component="C111",
            channel="PROJECT_MOUNT",
            root=tmp_path,
            instance="fixture",
            manifest_sha256="fixture",
            operation="change_status",
            scopes=(tmp_path,),
        )
        if project_grant
        else None
    )
    writer = AtomFileWriter(tmp_path, write_grant=grant)

    def denied():
        raise ProjectWriteDenied("Fixture denial")

    if project_grant:
        with pytest.raises(ProjectWriteDenied), writer.guard(denied):
            pytest.fail("A denied request must not enter the write guard")
        assert not source.exists() and target.read_bytes() == b"Origin"

    def source_before_recovery():
        source.stat()

    with writer.guard(source_before_recovery):
        assert source.read_bytes() == b"Origin"
        assert not target.exists()
    assert not (tmp_path / TRANSACTION).exists()


def test_project_write_lock_refuses_a_link_to_another_project(tmp_path):
    root = tmp_path / "project"
    lock = root / TRANSACTION.parent / "write.lock"
    lock.parent.mkdir(parents=True)
    foreign = tmp_path / "other-project" / "write.lock"
    foreign.parent.mkdir()
    foreign.write_bytes(b"other Project")
    lock.hardlink_to(foreign)
    grant = ProjectWriteGrant(
        component="C111",
        channel="PROJECT_MOUNT",
        root=root,
        instance="fixture",
        manifest_sha256="fixture",
        operation="change_status",
        scopes=(root,),
    )
    writer = AtomFileWriter(root, write_grant=grant)
    with patch("fcntl.flock") as lock_file:
        with (
            pytest.raises(ProjectWriteDenied, match="one link"),
            writer.guard(lambda: None),
        ):
            pytest.fail("A linked lock must not enter the write guard")
    lock_file.assert_not_called()
    assert list(lock.parent.iterdir()) == [lock]
    assert foreign.read_bytes() == b"other Project"
    lock.unlink()
    with writer.guard(lambda: None):
        assert lock.stat().st_nlink == 1


def test_collision_during_archive_write_refuses_after_rollback(
    project, monkeypatch
):
    reader, _, _ = project
    source = seed(project, "AN-S-1", 1, "draft", "Subject")
    original = source.read_bytes()
    link = transaction._link
    attempts = []

    def race(source_dir, source_name, target_dir, target_name):
        if source_name == "new-0" and target_name.startswith("AN-S-1@1-"):
            assert not source.exists()
            attempts.append(target_name)
            raise FileExistsError("Injected archive collision")
        return link(source_dir, source_name, target_dir, target_name)

    monkeypatch.setattr(transaction, "_link", race)
    with pytest.raises(
        FileExistsError, match="Occupied lifecycle destination"
    ):
        _change(project, "AN-S-1@1-draft", "archived")
    assert len(attempts) == 1
    assert source.read_bytes() == original
    assert not list((reader.root / COMPONENT / "09_archived").glob("*.md"))


def test_archives_draft_child_under_unpublished_epic(project):
    reader, _, _ = project
    epic = seed(project, "AN-T-1", 1, "draft", "Draft Epic", EPIC)
    child = seed(
        project,
        "AN-T-2",
        1,
        "draft",
        "Child task",
        TASK,
        owner=("AN-T-1", epic, EPIC),
    )
    archived = _change(project, "AN-T-2@1-draft", "archived")["saved"]
    assert archived["status"] == "archived"
    assert (reader.root / archived["path"]).parent == epic.with_suffix(
        ""
    ) / "09_archived"
    assert not child.exists() and epic.exists()


def test_publishing_epic_preserves_children_and_defers_replacement(project):
    epic = seed(project, "AN-T-1", 1, "draft", "Draft Epic", EPIC)
    owner = ("AN-T-1", epic, EPIC)
    seed(project, "AN-T-2", 1, "draft", "New child", TASK, owner=owner)
    old = seed(project, "AN-T-3", 1, "active", "Older Task", TASK)
    seed(
        project,
        "AN-T-4",
        1,
        "draft",
        "Replacement child",
        TASK,
        owner=owner,
        replaces=("AN-T-3@1",),
    )
    result = _change(project, "AN-T-1@1-draft", "in_queue")
    assert {item["atom_id"]: item["status"] for item in result["effects"]} == {
        "AN-T-1": "in_queue",
        "AN-T-2": "draft",
        "AN-T-4": "draft",
    }
    assert old.exists()


def test_archive_allocation_uses_versioned_filenames_without_reading_headers(
    project,
):
    source = seed(project, "AN-S-1", 1, "ready", "Ready subject")
    archived = source.parent.parent / "09_archived"
    archived.mkdir()
    (archived / "AN-S-1@12-DOM--other.md").touch()
    result = _change(project, "AN-S-1@1", "archived")
    assert result["saved"]["ref_id"] == "AN-S-1@1"
    assert not source.exists()


def test_archive_refuses_occupied_revision_with_different_filename(project):
    source = seed(project, "AN-S-1", 1, "draft", "Subject")
    occupied = seed(project, "AN-S-1", 1, "archived", "Different Summary")
    original, existing = source.read_bytes(), occupied.read_bytes()

    with pytest.raises(
        FileExistsError, match="Occupied lifecycle revision: AN-S-1@1"
    ):
        _change(project, "AN-S-1@1-draft", "archived")

    assert source.read_bytes() == original
    assert occupied.read_bytes() == existing


def test_source_edited_after_staging_is_preserved(project, monkeypatch):
    _reader, _, _ = project
    source = seed(project, "AN-S-1", 1, "ready", "Ready subject")
    edited = source.read_bytes() + b"An edit made during staging.\n"
    apply = transaction._apply

    def concurrent_edit(*args):
        source.write_bytes(edited)
        return apply(*args)

    monkeypatch.setattr(transaction, "_apply", concurrent_edit)
    with pytest.raises(ValueError, match="Lifecycle source changed"):
        _change(project, "AN-S-1@1", "archived")
    assert source.read_bytes() == edited


@pytest.mark.parametrize("side", ("source", "destination"))
def test_mount_link_is_denied_before_staging_a_move(tmp_path, side):
    project_root, outside = tmp_path / "project", tmp_path / "outside"
    project_root.mkdir()
    outside.mkdir()
    source = project_root / "source.md"
    destination = project_root / "destination.md"
    source.write_bytes(b"inside")
    (outside / "source.md").write_bytes(b"outside")
    link = project_root / "escape"
    link.symlink_to(outside, target_is_directory=True)
    if side == "source":
        source = link / source.name
    else:
        destination = link / destination.name

    writer = AtomFileWriter(project_root)
    with pytest.raises(ValueError, match="stay inside the Project"):
        with writer.changes((FileChange(source, destination),)):
            pytest.fail("Out-of-scope move was accepted")

    assert (project_root / "source.md").read_bytes() == b"inside"
    assert (outside / "source.md").read_bytes() == b"outside"
    assert not destination.exists()
    assert not (project_root / ".anechoic_tmp").exists()
