"""Executable AN-T-4185 controls on the released Project data roles."""

from contextlib import contextmanager
from hashlib import sha256
from importlib import import_module
from pathlib import PurePosixPath
from threading import Event
from types import SimpleNamespace

import duckdb
import pytest
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.COMPONENT_LIFECYCLE_TOOLS.component_rename__pub import (
    ComponentRename,
    rename_component,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.formal_rebuild_store import (
    create_formal_rebuild_store,
    publish_formal_result,
    stage_formal_inputs,
)
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.compile_project__pub import (
    compile_committed_catalog,
)

from test_an_t_4185_baseline import (
    accepted,
    capture_native,
    model_fixture,
    model_inputs,
    move_directory,
    project,
)

__all__ = ["accepted", "project"]

rebuilds = import_module(
    "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
    "FEATURE_IWE_CONSOLE_BACKEND.ORCHESTRATOR_C66.formal_rebuilds"
)
Orchestrator = import_module(
    "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
    "FEATURE_IWE_CONSOLE_BACKEND.ORCHESTRATOR_C66.ORCHESTRATOR_C66__shared"
).Orchestrator

MODEL = "model_build", "project"
STRUCTURE = "structure_refresh", "C14"


@contextmanager
def transaction(connection):
    connection.execute("BEGIN")
    try:
        yield
    except BaseException:
        connection.execute("ROLLBACK")
        raise
    else:
        connection.execute("COMMIT")


def stage(connection, inputs, *, project="first", basis="1"):
    with transaction(connection):
        stage_formal_inputs(connection, project, basis, inputs)
        connection.execute(
            "INSERT INTO ontology.applicable_model VALUES (?, ?, ?, 'model') "
            "ON CONFLICT (instance_id) DO NOTHING",
            [project, "bootstrap", project],
        )
        connection.execute(
            "INSERT OR REPLACE INTO ops.source_generations VALUES ('atoms', ?, 'model', ?)",
            [project, basis],
        )


def pending(connection, project="first"):
    reader = SimpleNamespace(
        instance_id=project,
        select=lambda sql: connection.execute(
            f"SELECT * FROM ({sql}) WHERE project = ?", [project]
        ).fetchall(),
    )
    return rebuilds.read_committed_jobs(reader)


def publish(connection, job, output, *, generation=None):
    def write_output(reader):
        reader.execute(
            "INSERT OR REPLACE INTO fixture_output VALUES (?, ?, ?, ?)",
            [job.project, job.rebuilder, job.scope, output],
        )
        if generation is not None:
            reader.execute(
                "UPDATE ontology.applicable_model SET id = ? WHERE instance_id = ?",
                [generation, job.project],
            )
        return True

    with transaction(connection):
        return publish_formal_result(connection, job, write_output)


def open_database(path):
    return duckdb.connect(str(path), config={"threads": 1})


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "fixture.duckdb"
    with open_database(path) as connection:
        connection.execute("CREATE SCHEMA ontology")
        connection.execute("CREATE SCHEMA ops")
        connection.execute("""
            CREATE TABLE ontology.applicable_model (
                instance_id VARCHAR PRIMARY KEY, id VARCHAR, manifest_sha256 VARCHAR,
                model_sha256 VARCHAR)
            """)
        connection.execute("""
            CREATE TABLE ops.source_generations (
                scope VARCHAR, manifest_sha256 VARCHAR, model_sha256 VARCHAR,
                generation VARCHAR, PRIMARY KEY (scope, manifest_sha256))
            """)
        create_formal_rebuild_store(connection)
        connection.execute("""
            CREATE TABLE fixture_output (project VARCHAR, rebuilder VARCHAR,
                scope VARCHAR, value VARCHAR, PRIMARY KEY (project, rebuilder, scope))
            """)
    return path


def test_prose_skip_removal_coverage_and_restart(database):
    with open_database(database) as connection:
        stage(connection, [(*MODEL, "model"), (*STRUCTURE, "component")])
        stage(connection, [(*STRUCTURE, "other")], project="second")
        for job in pending(connection):
            assert publish(connection, job, "prior")
        assert publish(
            connection, pending(connection, "second")[0], "second result"
        )
        stage(
            connection,
            [(*MODEL, "model"), (*STRUCTURE, "component")],
            basis="2",
        )
        assert pending(connection) == []

    with open_database(database) as connection:
        assert pending(connection) == pending(connection, "second") == []
        stage(connection, [(*MODEL, "model")], basis="3")
        assert pending(connection) == []
        stage(connection, [(*MODEL, "model"), (*STRUCTURE, None)], basis="4")
        (removed,) = pending(connection)
        assert removed.digest is None and removed.scope == "C14"
        assert publish(connection, removed, "removed")
        assert pending(connection) == []
        stage(
            connection,
            [(*MODEL, "model"), (*STRUCTURE, "component")],
            basis="5",
        )
        assert (
            pending(connection)[0].digest == sha256(b"component").hexdigest()
        )
        assert connection.execute("""
            SELECT value FROM fixture_output WHERE project = 'second'
            """).fetchall() == [("second result",)]


def test_only_formal_inputs_for_the_committed_atom_generation_are_visible(
    database,
):
    with (
        open_database(database) as connection,
        open_database(database) as reader,
    ):
        stage(connection, [(*MODEL, "first")])
        original = pending(reader)
        assert len(original) == 1
        with transaction(connection):
            connection.execute(
                "UPDATE ops.source_generations SET generation = '2'"
            )
            assert pending(connection) == []
            assert pending(reader) == original
            stage_formal_inputs(connection, "first", "2", [(*MODEL, "second")])
            assert pending(reader) == original
        (committed,) = pending(reader)
        assert (
            committed.basis[0] == "2"
            and committed.digest != original[0].digest
        )
        assert not publish(connection, original[0], "stale")
        assert publish(connection, committed, "admitted")


def test_restart_requires_applied_hashes_to_match_the_admitted_catalog(
    database,
):
    with open_database(database) as connection:
        stage(connection, [(*MODEL, "model"), (*STRUCTURE, "component")])
        model, component = pending(connection)
        assert publish(
            connection, model, "prior model", generation="catalog-1"
        )
        assert not publish(
            connection, component, "stale structure", generation="ignored"
        )
        assert publish(
            connection,
            pending(connection)[0],
            "prior structure",
            generation="catalog-2",
        )

    with open_database(database) as connection:
        assert pending(connection) == []
        # The released startup drops and then re-admits the lifecycle catalog.
        connection.execute("DELETE FROM ontology.applicable_model")
        assert pending(connection) == []
        connection.execute(
            "INSERT INTO ontology.applicable_model VALUES ('first', 'other-catalog', 'first', 'model')"
        )
        model, component = pending(connection)
        assert publish(
            connection, model, "fresh model", generation="catalog-3"
        )
        (fresh_component,) = pending(connection)
        assert fresh_component.scope == component.scope
        assert fresh_component.basis != component.basis
        assert publish(
            connection,
            fresh_component,
            "fresh structure",
            generation="catalog-4",
        )
        assert pending(connection) == []


def test_stale_publication_and_failed_marker_keep_prior_result(database):
    with open_database(database) as connection:
        stage(connection, [(*MODEL, "first")])
        assert publish(connection, pending(connection)[0], "first")
        stage(connection, [(*MODEL, "second")], basis="2")
        (stale,) = pending(connection)
        # The basis can change even when the current formal payload is identical.
        stage(connection, [(*MODEL, "second")], basis="3")
        assert not publish(connection, stale, "stale")
        (job,) = pending(connection)

        def fail_at_marker(conn):
            conn.execute("UPDATE fixture_output SET value = 'partial'")
            conn.execute("DROP TABLE ops.formal_rebuild_applied")
            return True

        with (
            pytest.raises(
                duckdb.CatalogException, match="formal_rebuild_applied"
            ),
            transaction(connection),
        ):
            publish_formal_result(connection, job, fail_at_marker)
        assert connection.execute(
            "SELECT value FROM fixture_output"
        ).fetchall() == [("first",)]
        assert pending(connection) == [job]
        with (
            pytest.raises(ValueError, match="output was not admitted"),
            transaction(connection),
        ):
            publish_formal_result(connection, job, lambda _: False)
        assert pending(connection) == [job]
        assert publish(connection, job, "second")
        assert pending(connection) == []


def test_watcher_polls_while_running_and_dispatches_model_first():
    model = rebuilds.FormalJob("first", *MODEL, "m1", ("1", "catalog"))
    component = rebuilds.FormalJob("first", *STRUCTURE, "s1", ("1", "catalog"))
    entered, polled, release, completed = (Event() for _ in range(4))
    calls = []

    def read():
        if completed.is_set():
            return []
        if entered.is_set():
            polled.set()
        return [component] if release.is_set() else [component, model]

    def build(job):
        calls.append(job)
        if job == model:
            entered.set()
            assert release.wait(3)
        else:
            completed.set()

    orchestrator = Orchestrator()
    orchestrator.start_formal_rebuilds(read, build)
    try:
        assert entered.wait(3)
        assert polled.wait(3)
        assert calls == [model]
        release.set()
        assert completed.wait(3)
        assert calls == [model, component]
        with pytest.raises(RuntimeError, match="Cannot start"):
            orchestrator.start_formal_rebuilds(read, build)
    finally:
        release.set()
        orchestrator.stop()


def test_watcher_retries_a_failed_job_until_the_applied_read_changes():
    job = rebuilds.FormalJob("first", *MODEL, "m1", ("1", "catalog"))
    completed = Event()
    calls = []

    def read():
        return [] if completed.is_set() else [job]

    def build(pending):
        calls.append(pending)
        if len(calls) == 1:
            raise RuntimeError("Injected builder failure")
        completed.set()

    watcher = rebuilds.FormalRebuildWatcher(read, build)
    watcher.start()
    try:
        assert completed.wait(3)
        assert calls == [job, job]
    finally:
        watcher.stop()


class FixtureDirectoryWriter:
    """Test adapter for the existing lower-level directory effect."""

    def __init__(self, root):
        self.root = root
        self.moves = 0

    @contextmanager
    def guard(self, project):
        assert project == "first"
        yield

    def witness(self, path):
        folder = self.root / path
        if not folder.exists():
            return None
        return sha256((folder / "pin.md").read_bytes()).hexdigest()

    def move(self, source, destination, witness):
        assert self.witness(source) == witness
        outcome = move_directory(
            self.root, self.root / source, self.root / destination
        )
        assert not outcome.errors
        self.moves += 1


def test_restart_after_rename_retries_restage_once_and_rebuilds(
    database, tmp_path
):
    (tmp_path / ".git").mkdir()
    source = PurePosixPath("OLD_C14")
    destination = PurePosixPath("NEW_C14")
    (tmp_path / source).mkdir()
    (tmp_path / source / "pin.md").write_text("Component witness")
    writer = FixtureDirectoryWriter(tmp_path)
    plan = ComponentRename(
        "first", "C14", source, destination, writer.witness(source)
    )

    def rename(value):
        return rename_component(value, directory_writer=writer)

    def execute(connection, restage):
        (job,) = pending(connection)
        return rebuilds.rebuild_formal(
            job,
            read=lambda wanted: rebuilds.FormalSnapshot(wanted, "before move"),
            build=lambda snapshot: rebuilds.FormalCandidate(
                snapshot.inputs,
                plan if snapshot.inputs == "before move" else None,
            ),
            publish=lambda key, value: publish(connection, key, value),
            rename=rename,
            restage=restage,
        )

    with open_database(database) as connection:
        stage(connection, [(*STRUCTURE, "old")])
        assert publish(connection, pending(connection)[0], "prior structure")
        stage(connection, [(*STRUCTURE, "new")], basis="2")
        (tmp_path / destination).mkdir()
        (tmp_path / destination / "pin.md").write_text("Occupied")
        with pytest.raises(ValueError, match="source or destination changed"):
            execute(connection, lambda *_: None)
        assert writer.moves == 0
        (tmp_path / destination / "pin.md").unlink()
        (tmp_path / destination).rmdir()
        assert not execute(connection, lambda *_: None)
        assert writer.moves == 1 and not (tmp_path / source).exists()
        assert pending(connection)

    with open_database(database) as connection:

        def restage(job, receipt, *, complete, payload="new"):
            stage(connection, [(*STRUCTURE, payload)], basis="3")
            (current_job,) = pending(connection)
            return rebuilds.RenameRestage(
                rebuilds.FormalSnapshot(current_job, "after move"),
                receipt,
                complete,
                writer.witness(destination),
            )

        assert not execute(
            connection, lambda *args: restage(*args, complete=False)
        )
        assert not execute(
            connection,
            lambda *args: restage(*args, complete=True, payload="newer"),
        )
        assert connection.execute(
            "SELECT value FROM fixture_output"
        ).fetchall() == [("prior structure",)]
        stage(connection, [(*STRUCTURE, "new")], basis="4")
        assert execute(connection, lambda *args: restage(*args, complete=True))
        assert writer.moves == 1
        assert pending(connection) == []
        assert connection.execute(
            "SELECT value FROM fixture_output"
        ).fetchall() == [("after move",)]


def test_committed_compilers_read_one_capture_and_reject_fallback(
    project, accepted, tmp_path
):
    inputs, _, original, descriptor = accepted
    captured = model_inputs(
        project, capture_native(project), include_spec_rows=True
    )
    stage_dir = tmp_path / "candidate"
    stage_dir.mkdir()
    args = model_fixture.model_args(
        stage_dir, project.root, project.manifest_sha256
    )
    project.manifest_path.unlink()

    result = compile_committed_catalog(
        args,
        captured["spec_rows"],
        captured["manifest_path"],
        accepted_model=descriptor,
    )
    assert result["structure"] == original["structure"]
    result = compile_committed_catalog(
        args,
        captured["spec_rows"],
        captured["manifest_path"],
        accepted_model=descriptor,
        model_inputs=inputs,
    )
    assert result["model"]["model_sha256"] == descriptor["model_sha256"]

    args.generation = tmp_path / "rejected"
    args.generation.mkdir()
    with pytest.raises(ValueError, match="No active Model Claims"):
        compile_committed_catalog(
            args,
            captured["spec_rows"],
            captured["manifest_path"],
            accepted_model=descriptor,
            model_inputs={**inputs, "has_c9": True},
        )
