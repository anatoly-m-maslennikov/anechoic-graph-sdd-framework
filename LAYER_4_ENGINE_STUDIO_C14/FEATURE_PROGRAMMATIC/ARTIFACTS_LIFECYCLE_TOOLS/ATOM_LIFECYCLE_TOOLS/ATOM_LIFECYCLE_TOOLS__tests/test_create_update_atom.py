from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

import pytest

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_READER.atom_file_reader__pub import (
    AtomFileReader,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.atom_file_writer__pub import (
    AtomFileWriter,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CREATE_UPDATE_ATOM.create_update_atom__pub import (
    create_update_atom,
)
from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.database_reader__pub import (
    DatabaseReader,
)


SPEC = {
    "atom_family": "SPEC",
    "container": {"component": "C1"},
    "tier": 2,
    "context": {"template": "solution", "lens": "SPEC"},
}
TICKET = {
    "atom_family": "TKT",
    "container": {"component": "C1"},
    "priority": 2,
    "context": {"template": "epic"},
}
CONTROL = Path(".anechoic_test")


@pytest.fixture
def project(tmp_path):
    return AtomFileReader(tmp_path, "AN"), AtomFileWriter(tmp_path, CONTROL)


def _database(calls, path=None, *, status="draft"):
    def validate(header, body):
        assert header["state"]["status"] == status
        assert "## Summary" in body

    def template(family, name):
        calls.append(("template", family, name))
        return validate

    def component(component_id):
        calls.append(("component", component_id))
        return CONTROL / "APP_C1"

    def projection(reference):
        calls.append(("projected", reference.atom_id))
        return path

    return DatabaseReader(template, component, projection)


def _seed(writer, path, atom_id, version, status, text, header=SPEC):
    return writer.create(
        path,
        {
            **header,
            "atom_id": atom_id,
            "state": {"version": version, "status": status},
        },
        f"## Summary\n\n{text}\n",
    )


def test_fresh_draft_allocates_from_filenames_and_skips_runtime(project):
    reader, writer = project
    root_carrier = reader.root / "AN-S-80-SPEC--root.md"
    root_carrier.write_text("Allocation must not parse this carrier")
    archived = reader.root / CONTROL / "09_archived"
    archived.mkdir(parents=True)
    (archived / "AN-S-100@3-SPEC--older.md").touch()
    for directory in (
        ".anechoic_runtime",
        ".anechoic_tmp",
        "000_ANECHOIC_framework",
    ):
        ignored = reader.root / directory
        ignored.mkdir(exist_ok=True)
        (ignored / "AN-S-999-SPEC--generated.md").touch()

    calls = []
    result = create_update_atom(
        reader, writer, _database(calls), header=SPEC, summary="Fresh draft"
    )

    assert result["ref_id"] == "AN-S-101@1-draft"
    assert result["path"] == (
        ".anechoic_test/APP_C1/01_draft/AN-S-101@1-draft-SPEC-SOLUTION--fresh-draft.md"
    )
    assert reader.read(result["path"]).header == result["header"]
    assert calls == [("template", "SPEC", "solution"), ("component", "C1")]


def test_exact_selectors_and_same_id_revision(project):
    reader, writer = project
    _seed(writer, "AN-S-5-SPEC--active.md", "AN-S-5", 7, "active", "Active")
    _seed(writer, "AN-S-50-SPEC--other.md", "AN-S-50", 30, "active", "Other")
    _seed(
        writer, "02_ready/AN-S-5-SPEC--ready.md", "AN-S-5", 8, "ready", "Ready"
    )
    _seed(
        writer,
        "09_archived/AN-S-5@4-SPEC--old.md",
        "AN-S-5",
        4,
        "archived",
        "Old",
    )
    _seed(
        writer,
        "01_draft/AN-S-5@11-draft-SPEC--draft.md",
        "AN-S-5",
        11,
        "draft",
        "Draft",
    )
    database = _database([])

    with pytest.raises(ValueError, match="found 0"):
        create_update_atom(reader, writer, database, atom_id="AN-S-5@11")

    selectors = [
        ("AN-S-5", 12, "Active", "AN-S-5@7"),
        ("AN-S-5@11-draft", 13, "Draft", "AN-S-5@11-draft"),
        ("AN-S-5@4", 14, "Old", "AN-S-5@4"),
        ("AN-S-5@8", 15, "Ready", "AN-S-5@8"),
    ]
    for source, version, title, predecessor in selectors:
        result = create_update_atom(reader, writer, database, atom_id=source)
        assert result["ref_id"] == f"AN-S-5@{version}-draft"
        assert result["content"] == f"## Summary\n\n{title}\n"
        assert result["header"]["relations"]["IS_REPLACEMENT_FOR"] == [
            predecessor
        ]


def test_copy_inherits_relations_and_uses_current_file_in_database_mode(
    project,
):
    reader, writer = project
    relations = {"IS_REPLACEMENT_FOR": ["AN-S-1@1"], "SERVES": ["AN-S-2"]}
    path = _seed(
        writer,
        "01_draft/AN-S-3@2-draft-SPEC--source.md",
        "AN-S-3",
        2,
        "draft",
        "Source",
        {**SPEC, "relations": relations},
    )
    path.write_bytes(path.read_bytes() + b"\n## Work\n\nCurrent file text.\n")
    before = path.read_bytes()
    calls = []

    result = create_update_atom(
        reader,
        writer,
        _database(calls, path),
        atom_id="AN-S-3@2-draft",
        copy=True,
        summary="New copy",
        read_mode="database",
    )

    assert result["ref_id"] == "AN-S-4@1-draft"
    assert result["content"].endswith("Current file text.\n")
    assert result["header"]["relations"] == relations
    assert path.read_bytes() == before
    assert calls == [
        ("projected", "AN-S-3"),
        ("template", "SPEC", "solution"),
        ("component", "C1"),
    ]


def test_task_uses_its_current_epic_companion_directory(project):
    reader, writer = project
    _seed(
        writer,
        CONTROL / "__TICKETS/TASKS/01_draft/AN-T-1@3-draft-EPIC--epic.md",
        "AN-T-1",
        3,
        "draft",
        "Epic",
        TICKET,
    )
    epic = _seed(
        writer,
        CONTROL / "__TICKETS/TASKS/in_queue/AN-T-1-EPIC--epic.md",
        "AN-T-1",
        2,
        "in_queue",
        "Epic",
        TICKET,
    )
    header = {
        **TICKET,
        "container": {"atom": "AN-T-1"},
        "context": {"template": "task"},
    }
    result = create_update_atom(
        reader,
        writer,
        _database([]),
        header=header,
        summary="Child task",
    )
    expected = (
        epic.with_suffix("") / "01_draft/AN-T-2@1-draft-TASK--child-task.md"
    )
    assert reader.root / result["path"] == expected
    assert expected.exists()


def test_task_uses_the_only_draft_epic_companion_directory(project):
    reader, writer = project
    epic = _seed(
        writer,
        CONTROL / "__TICKETS/TASKS/01_draft/AN-T-1@1-draft-EPIC--epic.md",
        "AN-T-1",
        1,
        "draft",
        "Epic",
        TICKET,
    )
    header = {
        **TICKET,
        "container": {"atom": "AN-T-1"},
        "context": {"template": "task"},
    }
    result = create_update_atom(
        reader, writer, _database([]), header=header, summary="Child task"
    )
    path = reader.root / result["path"]
    assert path.parent == epic.with_suffix("") / "01_draft"
    assert reader.read(path).header["container"] == {"atom": "AN-T-1"}


def test_wrong_projected_version_falls_back_to_exact_carrier(project):
    reader, writer = project
    active = _seed(writer, "AN-S-1-SPEC--now.md", "AN-S-1", 2, "active", "Now")
    _seed(
        writer,
        "09_archived/AN-S-1@1-SPEC--old.md",
        "AN-S-1",
        1,
        "archived",
        "Old",
    )
    result = create_update_atom(
        reader,
        writer,
        _database([], active),
        atom_id="AN-S-1@1",
        copy=True,
        read_mode="database",
    )
    assert result["content"] == "## Summary\n\nOld\n"


def test_ambiguous_active_reference_is_an_error(project):
    reader, writer = project
    for folder in ("first", "second"):
        _seed(
            writer,
            f"{folder}/AN-S-1-SPEC--active.md",
            "AN-S-1",
            2,
            "active",
            "Active",
        )
    with pytest.raises(ValueError, match="found 2"):
        create_update_atom(reader, writer, _database([]), atom_id="AN-S-1")


def test_write_guard_serializes_fresh_allocations(project):
    reader, writer = project
    ready = Barrier(2)

    def create(title):
        ready.wait()
        return create_update_atom(
            reader,
            AtomFileWriter(writer.root, CONTROL),
            _database([]),
            header=SPEC,
            summary=title,
        )["atom_id"]

    with ThreadPoolExecutor(max_workers=2) as pool:
        ids = set(pool.map(create, ("First", "Second")))
    assert ids == {"AN-S-1", "AN-S-2"}


def test_writer_rejects_collision_and_symlink_destination(project):
    reader, writer = project
    target = _seed(writer, "AN-S-3-SPEC--old.md", "AN-S-3", 1, "active", "Old")
    before = target.read_bytes()
    with pytest.raises(FileExistsError):
        writer.create(target, SPEC, "New content")
    assert target.read_bytes() == before

    directory = reader.root / "linked"
    directory.symlink_to(reader.root.parent, target_is_directory=True)
    with pytest.raises(ValueError, match="stay inside the Project"):
        writer.create(directory / target.name, SPEC, "New content")
