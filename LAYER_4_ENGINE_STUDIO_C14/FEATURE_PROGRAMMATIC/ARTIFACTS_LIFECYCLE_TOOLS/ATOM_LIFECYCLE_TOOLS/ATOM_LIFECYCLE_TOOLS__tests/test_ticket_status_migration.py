from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CHANGE_ATOM_STATUS.ticket_status_migration import (
    migrate_ticket_statuses,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS__tests.test_change_atom_status import (
    EPIC,
    TASK,
    project as project,
    seed,
)


def test_migration_uses_original_status_once_and_relocates_companions(project):
    reader, writer, _ = project
    epic = seed(project, "AN-T-2", 1, "backlog", "Queued Epic", EPIC)
    old_working = seed(project, "AN-T-3", 1, "in_queue", "Working Task", TASK)
    branch = old_working.parent.parent
    working = old_working.rename(branch / old_working.name)
    child = seed(
        project,
        "AN-T-4",
        1,
        "done",
        "Finished Child",
        TASK,
        owner=("AN-T-2", epic, EPIC),
    )
    attachment = epic.with_suffix("") / "notes.txt"
    attachment.write_text("Keep the user file")
    raw_epic = epic.read_bytes()
    raw_child = child.read_bytes()

    preview = migrate_ticket_statuses(reader, writer)
    assert preview == {
        "backlog_to_in_queue": 1,
        "in_queue_to_active": 1,
        "files": 4,
        "applied": False,
    }
    live = migrate_ticket_statuses(reader, writer, apply=True)
    assert live == {**preview, "applied": True}
    new_epic = epic.parent.with_name("in_queue") / epic.name
    assert new_epic.read_bytes() == raw_epic.replace(
        b"status: backlog", b"status: in_queue"
    )
    assert (
        new_epic.with_suffix("") / child.relative_to(epic.with_suffix(""))
    ).read_bytes() == raw_child
    assert (
        new_epic.with_suffix("") / attachment.name
    ).read_text() == "Keep the user file"
    assert reader.read(working).header["state"]["status"] == "active"
    assert migrate_ticket_statuses(reader, writer, apply=True)["files"] == 0
