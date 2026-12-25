"""Joined C201/C203/C211 native staging checks; run from a disposable Git archive."""

import argparse
import json
import time
from dataclasses import replace
from pathlib import Path
from uuid import uuid4

from watchdog.observers.polling import PollingObserver

from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.watch.source_watcher__pub import (
    SourceWatcher,
)

from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._staging import (
    START_ATTEMPT,
)
from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.tests.c211_process import (
    C211_ATOMS,
)
from ..project_staging_runtime import (
    ProjectStagingBinding,
    ProjectStagingRuntime,
)
from .native_fixture import drop_relay, native_project


class ObservedWatcher(SourceWatcher):
    def __init__(self, project, control):
        super().__init__(
            project,
            control,
            observer_factory=lambda: PollingObserver(timeout=0.05),
        )
        self.settled = False

    def await_move(
        self, source: Path, destination: Path, timeout: float
    ) -> bool:
        """Observe both sides without draining or modifying the real event batch."""
        old = source.relative_to(self._root).as_posix()
        new = destination.relative_to(self._root).as_posix()
        queue = self._changes

        def observed():
            return any(
                event["old_path"] == old for event in queue.queue
            ) and any(event["new_path"] == new for event in queue.queue)

        with queue.not_empty:
            return queue.not_empty.wait_for(observed, timeout)

    def close(self):
        super().close()
        self.settled = True


def prepare_source(root):
    project = root / "project"
    atoms = project / "_anechoic"
    atoms.mkdir(parents=True)
    artifact = C211_ATOMS / "AN-S-5352-SWE-DECLARED_PACKAGE--load-anechoic.md"
    source = atoms / artifact.name
    source.write_bytes(artifact.read_bytes())
    return project, atoms, source


def reader(adapter, grants):
    db = adapter(grants.reader)
    handle = db.open_read("inspect-open")

    def rows(sql):
        return db.read_sql(
            handle, f"read-{uuid4().hex}", sql, context=grants.read
        )["data"]["rows"]

    return rows


def make_owner(binding, observers):
    def watch(root, control):
        result = ObservedWatcher(root, control)
        observers.append(result)
        return result

    return ProjectStagingRuntime(binding, _watcher_factory=watch)


def await_batch(owner, attempt, generation):
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        reply = owner.poll(attempt, generation, timeout=0.15)
        if reply is not None:
            return reply
    raise AssertionError("No admitted watcher batch")


def assert_frozen(owner):
    try:
        owner.poll("never-dispatched", "never-accepted")
    except RuntimeError:
        pass
    else:
        raise AssertionError("A frozen owner dispatched another batch")


def verify_staged_history(rows, source, moved, evidence):
    records = rows(
        "SELECT filename, header, content, valid_from, valid_until FROM anechoic_loader.stg_atoms ORDER BY valid_from"
    )
    assert [(path, start, end) for path, _, _, start, end in records] == [
        (source.name, 1, 2),
        (source.name, 2, 3),
        (moved.name, 3, None),
    ], records
    for _, header, _, _, _ in records:
        assert json.loads(header)["atom_id"] == "AN-S-5352"
    initial, edited, renamed = (
        json.loads(content) for _, _, content, _, _ in records
    )
    assert "Runtime Fixture" not in initial
    assert edited == renamed == {**initial, "Runtime Fixture": evidence}


def reject_foreign_grant(binding, observers):
    wrong = replace(binding.batch_grant, instance_id="foreign-instance")
    try:
        make_owner(replace(binding, batch_grant=wrong), observers)
    except ValueError:
        assert observers == []
    else:
        raise AssertionError("Foreign grant admitted before watcher startup")


def check_start_edit_stop(binary):
    with native_project(binary) as (root, scope, _, grants, adapter):
        project, atoms, source = prepare_source(root)
        authored = source.read_text()
        db = adapter(grants.writer)
        binding = ProjectStagingBinding(
            project,
            atoms,
            scope,
            db,
            db.open_write("live-owner"),
            grants.statement,
            grants.batch,
        )
        observers = []
        reject_foreign_grant(binding, observers)
        owner = make_owner(binding, observers)
        try:
            first = owner.start("foreground", "g1")
            assert first.result is not None, first
            assert (
                first.result.request.generation == "g1" and len(observers) == 1
            )
            assert (
                owner.status.active
                and owner.status.generation == "g1"
                and owner.status.pending is None
            )
            evidence = "    authored code\n\ntrailing spaces  "
            source.write_text(
                authored.rstrip("\n")
                + f"\n\n## Runtime Fixture\n\n{evidence}\n"
            )
            edit = await_batch(owner, "edit", "g2")
            assert edit.result is not None, edit
            assert edit.result.request.previous_generation == "g1"
            moved = atoms / "moved.md"
            source.rename(moved)
            move = await_batch(owner, "move", "g3")
            assert move.result is not None, move
            assert move.result.request.previous_generation == "g2"
            assert owner.status.generation == "g3" and not owner.status.frozen
            verify_staged_history(
                reader(adapter, grants), source, moved, evidence
            )
        finally:
            stopped = owner.stop()
        assert (
            not stopped.active and len(observers) == 1 and observers[0].settled
        )
        assert stopped.generation == "g3" and stopped.pending is None


def check_refused_attempt(binary):
    with native_project(binary) as (root, scope, _, grants, adapter):
        project, atoms, source = prepare_source(root)
        db = adapter(grants.writer)
        writer = db.open_write("refusal-owner")
        owner = make_owner(
            ProjectStagingBinding(
                project,
                atoms,
                scope,
                db,
                writer,
                grants.statement,
                grants.batch,
            ),
            [],
        )
        try:
            assert owner.start("baseline", "r1").result
            db.write_sql(
                writer,
                "seed-attempt",
                "seed-attempt",
                START_ATTEMPT,
                ["occupied"],
                context=grants.statement,
            )
            source.rename(atoms / "rename.md")
            reply = await_batch(owner, "occupied", "r2")
            assert (
                reply.error is not None
                and not reply.is_unknown
                and reply.confirmed_effects == ()
            )
            status = owner.status
            assert (
                status.frozen
                and not status.uncertain
                and status.generation == "r1"
            )
            assert status.pending is not None, status
            assert (
                status.pending.attempt_id == "occupied" and status.raw_events
            )
            assert_frozen(owner)
            assert reader(adapter, grants)(
                "SELECT attempt_id, status, generation FROM "
                "anechoic_loader.stg_ops_load_attempts ORDER BY attempt_id"
            ) == [
                ["baseline", "done", "r1"],
                ["occupied", "started", None],
            ]
        finally:
            owner.stop()


def check_unknown_commit(binary):
    with native_project(binary) as (root, scope, sock, grants, adapter):
        project, atoms, source = prepare_source(root)
        relay_path = root / "relay.sock"
        with drop_relay(relay_path, sock, "uncertain/stage") as relay:
            db = adapter(grants.writer, relay_path)
            binding = ProjectStagingBinding(
                project,
                atoms,
                scope,
                db,
                db.open_write("uncertainty-owner"),
                grants.statement,
                grants.batch,
            )
            owner = make_owner(binding, [])
            try:
                assert owner.start("baseline", "u1").result
                source.rename(atoms / "rename.md")
                reply = await_batch(owner, "uncertain", "u2")
                assert reply.is_unknown and len(reply.confirmed_effects) == 1
                status = owner.status
                assert status.uncertain and status.generation == "u1"
                assert status.pending is not None, status
                assert status.pending.generation == "u2" and status.raw_events
                assert_frozen(owner)
                assert (
                    relay.settled
                    and relay.forwards == 1
                    and not relay.failures
                )
                assert reader(adapter, grants)(
                    "SELECT status, generation FROM anechoic_loader.stg_ops_load_attempts "
                    "WHERE attempt_id = 'uncertain'"
                ) == [["done", "u2"]]
            finally:
                stopped = owner.stop()
            assert stopped.pending is not None, stopped
            assert (
                not stopped.active
                and stopped.uncertain
                and stopped.pending.generation == "u2"
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[3]
    if (repo / ".git").exists():
        parser.error(
            "Run the native process check from an isolated Git archive"
        )
    binary = args.binary.resolve(strict=True)
    for check in (
        check_start_edit_stop,
        check_refused_attempt,
        check_unknown_commit,
    ):
        check(binary)
        print(f"PASS {check.__name__}", flush=True)


if __name__ == "__main__":
    main()
