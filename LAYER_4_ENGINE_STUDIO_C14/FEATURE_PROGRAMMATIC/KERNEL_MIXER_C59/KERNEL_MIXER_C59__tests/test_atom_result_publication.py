"""Check retained results when watched Atom facts are published."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Barrier, Event
from pathlib import Path
from types import MethodType, SimpleNamespace
from unittest.mock import Mock, patch

from pydantic import BaseModel

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_process_client__pub import (
    capture_project,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__tests import (
    test_atom_stage_recovery as fixture,
)


@contextmanager
def _transaction(store):
    store._connection.execute("BEGIN TRANSACTION")
    try:
        yield
        store._connection.execute("COMMIT")
    except BaseException:
        store._connection.execute("ROLLBACK")
        raise


class _WatcherSelection(BaseModel):
    root: Path
    control_relative: str | Path
    instance_id: str
    manifest_sha256: str
    control_root: Path | None = None


class AtomResultPublicationTests(fixture.AtomStageRecoveryTests):
    test_failed_replacement_restores_sources_projection_and_graph = None
    test_rejected_duplicates_are_staged_through_edits_and_offline_removal = (
        None
    )

    def _watcher_retry_after_intervening_rebuild(self, *, expire):
        import datetime as dt

        from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.native_query_rebuild import (
            NativeQueryRebuild,
        )
        from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.native_query_runtime import (
            NativeQueryRuntime,
        )
        from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.watcher_change_log import (
            WatcherChangeLog,
        )

        now = dt.datetime(2030, 1, 1, tzinfo=dt.UTC)
        selection, owner, store = self.selection, self.owner, self.store
        owner._change_log = WatcherChangeLog(selection.root)
        bound = _WatcherSelection(
            root=selection.root,
            control_relative=selection.control_relative,
            instance_id="project",
            manifest_sha256=selection.manifest_sha256,
        )
        epoch = "00000000-0000-4000-8000-0000000000aa"
        owner._watcher_batches = owner._change_log.batch_owner(
            bound, owner_epoch=epoch
        )
        event = {
            "operation": "create",
            "old_path": None,
            "new_path": "_anechoic_test/a",
        }
        request = {
            "instance_id": "project",
            "manifest_sha256": selection.manifest_sha256,
            "owner_epoch": epoch,
            "delivery_sequence": 1,
            "batch_id": "00000000-0000-4000-8000-000000000001",
            "events": [event, event],
        }
        with patch.object(WatcherChangeLog, "_now", side_effect=lambda: now):
            entry = owner._watcher_batches.admit(request)
            before = owner._change_log._path.read_bytes()
            if expire:
                now += dt.timedelta(hours=49)
            with store._lock, _transaction(store):
                NativeQueryRebuild._rebuild_observations(
                    owner, store, "change_log", []
                )
            expected = 0 if expire else 2
            self.assertEqual(
                expected,
                store._connection.execute(
                    "SELECT count(*) FROM ops.change_log"
                ).fetchone()[0],
            )
            with store._lock, _transaction(store):
                NativeQueryRuntime._stage_watcher_entry(owner, store, entry)
            self.assertEqual(
                expected,
                store._connection.execute(
                    "SELECT count(*) FROM ops.change_log"
                ).fetchone()[0],
            )
            if not expire:
                self.assertEqual(before, owner._change_log._path.read_bytes())
            self.assertEqual(request["batch_id"], entry["receipt"]["batch_id"])

    def test_watcher_retry_after_rebuild_uses_snapshot_without_duplicates(
        self,
    ):
        self._watcher_retry_after_intervening_rebuild(expire=False)

    def test_watcher_retry_after_rebuild_expiry_uses_retained_snapshot(self):
        self._watcher_retry_after_intervening_rebuild(expire=True)

    def test_rebind_refreshes_snapshot_after_owner_rebuild_expiry(self):
        import datetime as dt

        from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.native_query_rebuild import (
            NativeQueryRebuild,
        )
        from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.native_query_runtime import (
            NativeQueryRuntime,
        )
        from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.watcher_change_log import (
            WatcherChangeLog,
        )

        now = dt.datetime(2030, 1, 1, tzinfo=dt.UTC)
        selection, owner, store = self.selection, self.owner, self.store
        owner._change_log = WatcherChangeLog(selection.root)
        common = {
            "root": selection.root,
            "control_root": selection.root / selection.control_relative,
            "control_relative": selection.control_relative,
            "instance_id": "project",
        }
        old = _WatcherSelection(**common, manifest_sha256="old")
        new = _WatcherSelection(**common, manifest_sha256="new")
        epoch = "00000000-0000-4000-8000-0000000000aa"
        batches = owner._watcher_batches = owner._change_log.batch_owner(
            old, owner_epoch=epoch
        )
        event = {
            "operation": "create",
            "old_path": None,
            "new_path": "_anechoic_test/a",
        }
        with patch.object(WatcherChangeLog, "_now", side_effect=lambda: now):
            admitted = batches.admit(
                {
                    "instance_id": "project",
                    "manifest_sha256": "old",
                    "owner_epoch": epoch,
                    "delivery_sequence": 1,
                    "batch_id": "00000000-0000-4000-8000-000000000001",
                    "events": [event, event],
                }
            )
            rebound = batches.rebind(admitted["receipt"], new)
            now += dt.timedelta(hours=49)
            with store._lock, _transaction(store):
                NativeQueryRebuild._rebuild_observations(
                    owner, store, "change_log", []
                )
            before = owner._change_log._path.read_bytes()
            from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
                StaleProjectionBasis,
            )

            with patch(
                "FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.query_services.native_query_runtime.check_native_manifest"
            ):
                with self.assertRaises(StaleProjectionBasis):
                    NativeQueryRuntime._watcher_entry(
                        owner, rebound["receipt"], selection=new
                    )
                self.assertEqual("uncommitted", rebound["sql_state"])
                rebound["sql_state"] = "unknown"
                with self.assertRaises(ValueError) as refused:
                    NativeQueryRuntime._watcher_entry(
                        owner, rebound["receipt"], selection=new
                    )
                self.assertIs(type(refused.exception), ValueError)
                rebound["sql_state"] = "uncommitted"
            self.assertEqual(owner._change_log._path.read_bytes(), before)
            self.assertEqual(
                0,
                store._connection.execute(
                    "SELECT count(*) FROM ops.change_log"
                ).fetchone()[0],
            )
            refreshed = batches.rebind(rebound["receipt"], new)
            self.assertNotEqual(refreshed["receipt"], rebound["receipt"])
            self.assertEqual(
                refreshed["history_revision"], batches.revision([])
            )
            self.assertIs(batches.rebind(refreshed["receipt"], new), refreshed)
            self.assertEqual(owner._change_log._path.read_bytes(), before)
            with self.assertRaises(ValueError):
                batches.lookup(rebound["receipt"])
            with store._lock, _transaction(store):
                NativeQueryRuntime._stage_watcher_entry(
                    owner, store, refreshed
                )
            self.assertEqual(
                0,
                store._connection.execute(
                    "SELECT count(*) FROM ops.change_log"
                ).fetchone()[0],
            )
            self.assertEqual(
                admitted["receipt"]["batch_id"],
                refreshed["receipt"]["batch_id"],
            )

    def test_watcher_rebuild_tracks_expiry_and_refuses_disappeared_history(
        self,
    ):
        import datetime as dt

        from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.native_query_rebuild import (
            NativeQueryRebuild,
        )
        from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.watcher_change_log import (
            WatcherChangeLog,
        )

        now = dt.datetime(2030, 1, 1, tzinfo=dt.UTC)
        selection, owner, store = self.selection, self.owner, self.store
        owner._change_log = WatcherChangeLog(selection.root)
        bound = _WatcherSelection(
            root=selection.root,
            control_relative=selection.control_relative,
            instance_id="project",
            manifest_sha256=selection.manifest_sha256,
        )
        epoch = "00000000-0000-4000-8000-0000000000aa"
        owner._watcher_batches = owner._change_log.batch_owner(
            bound, owner_epoch=epoch
        )
        request = {
            "instance_id": "project",
            "manifest_sha256": selection.manifest_sha256,
            "owner_epoch": epoch,
            "delivery_sequence": 1,
            "batch_id": "00000000-0000-4000-8000-000000000001",
            "events": [
                {
                    "operation": "create",
                    "old_path": None,
                    "new_path": "_anechoic_test/a",
                }
            ],
        }
        with patch.object(WatcherChangeLog, "_now", side_effect=lambda: now):
            first = owner._watcher_batches.admit(request)
            first["sql_state"] = "committed"
            owner._watcher_batches.acknowledge(first["receipt"], "completed")
            now += dt.timedelta(hours=49)
            with store._lock, _transaction(store):
                NativeQueryRebuild._rebuild_observations(
                    owner, store, "change_log", []
                )
            self.assertEqual([], owner._change_log._read())
            second = owner._watcher_batches.admit(
                request
                | {
                    "delivery_sequence": 2,
                    "batch_id": "00000000-0000-4000-8000-000000000002",
                }
            )
            self.assertEqual("active", second["delivery_state"])
            owner._change_log._path.unlink()
            with (
                self.assertRaisesRegex(Exception, "history unavailable"),
                store._lock,
                _transaction(store),
            ):
                NativeQueryRebuild._rebuild_observations(
                    owner, store, "change_log", []
                )

    def test_watcher_history_rolls_back_with_atom_results_and_reconciles(self):
        from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.native_query_runtime import (
            NativeQueryRuntime,
        )
        from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.watcher_change_log import (
            WatcherChangeLog,
        )

        selection, owner, store = self.selection, self.owner, self.store
        owner._workspaces = SimpleNamespace(replace_result_ids=Mock())
        owner._capture = owner._project(
            store, capture=capture_project(selection)
        )
        owner._change_log = WatcherChangeLog(selection.root)
        event = {
            "operation": "create",
            "old_path": None,
            "new_path": f"{selection.control_relative}/AN-S-3--new.md",
        }
        bound = _WatcherSelection(
            root=selection.root,
            control_relative=selection.control_relative,
            instance_id="project",
            manifest_sha256=selection.manifest_sha256,
        )
        epoch = "00000000-0000-4000-8000-0000000000aa"
        owner._watcher_batches = owner._change_log.batch_owner(
            bound, owner_epoch=epoch
        )
        entry = owner._watcher_batches.admit(
            {
                "instance_id": "project",
                "manifest_sha256": selection.manifest_sha256,
                "owner_epoch": epoch,
                "delivery_sequence": 1,
                "batch_id": "00000000-0000-4000-8000-000000000001",
                "events": [event],
            }
        )
        owner._stage_watcher_entry = MethodType(
            NativeQueryRuntime._stage_watcher_entry, owner
        )
        affected = store.run("SELECT new_path FROM change_log")
        self._write_atom(
            selection.control_root / "AN-S-3--new.md", "New", atom_id="AN-S-3"
        )
        capture = capture_project(selection)
        original = store.prepare_result_rebuild

        def fail(*args, **kwargs):
            original(*args, **kwargs)
            raise ValueError("injected result refresh failure")

        with (
            patch.object(store, "prepare_result_rebuild", side_effect=fail),
            self.assertRaisesRegex(
                ValueError, "injected result refresh failure"
            ),
        ):
            owner._publish_atom_capture(
                store, capture, selection, watcher=entry
            )
        self.assertEqual("unknown", entry["sql_state"])
        self.assertEqual([], store.page(affected["query_id"], 0)["rows"])
        self.assertEqual(1, len(owner._change_log._read()))
        owner._capture = owner._publish_atom_capture(
            store, capture, selection, watcher=entry
        )
        self.assertEqual(
            [[event["new_path"]]], store.page(affected["query_id"], 0)["rows"]
        )

    def test_atom_publication_refreshes_affected_results_atomically(self):
        selection, owner, store = self.selection, self.owner, self.store
        owner._workspaces = SimpleNamespace(replace_result_ids=Mock())
        owner._capture = owner._project(
            store, capture=capture_project(selection)
        )
        atom = store.run(
            "SELECT reference FROM atoms WHERE reference = 'AN-S-3'"
        )
        carrier = store.run(
            "SELECT relative_path FROM src.atom_carriers "
            "WHERE relative_path LIKE '%AN-S-3--new.md'"
        )
        role = store.run(
            "SELECT a.carrier_key FROM mrt.atoms a JOIN int.atom_projection_carriers c "
            "USING (carrier_key) WHERE c.reference = 'AN-S-3'"
        )
        graph = store.run(
            "SELECT ref FROM GRAPH_TABLE(anechoic MATCH (v:Reference) "
            "COLUMNS (v.ref)) WHERE ref = 'AN-S-3'"
        )
        generation = store.run(
            "SELECT generation::VARCHAR FROM ops.source_generations "
            "WHERE scope = 'atoms'"
        )
        unaffected = store.run("SELECT 'GRAPH_TABLE' AS value")
        alias = store.run("SELECT 42 AS graph_table")
        self._write_atom(
            selection.control_root / "AN-S-3--new.md", "New", atom_id="AN-S-3"
        )
        updated = capture_project(selection)
        owner._capture = owner._publish_atom_capture(store, updated, selection)
        self.assertEqual(
            atom["query_id"], store.resolve_result_selector(atom["query_id"])
        )
        self.assertEqual(
            graph["query_id"], store.resolve_result_selector(graph["query_id"])
        )
        self.assertEqual(
            [["AN-S-3"]],
            store.page(store.resolve_result_selector(atom["query_id"]), 0)[
                "rows"
            ],
        )
        self.assertEqual(
            1,
            len(
                store.page(
                    store.resolve_result_selector(carrier["query_id"]), 0
                )["rows"]
            ),
        )
        self.assertEqual(
            [["AN-S-3"]],
            store.page(store.resolve_result_selector(graph["query_id"]), 0)[
                "rows"
            ],
        )
        self.assertEqual([], role["rows"])
        self.assertEqual(1, len(store.page(role["query_id"], 0)["rows"]))
        refreshed_generation = store.resolve_result_selector(
            generation["query_id"]
        )
        self.assertNotEqual(
            generation["rows"], store.page(refreshed_generation, 0)["rows"]
        )
        self.assertEqual(
            unaffected["query_id"],
            store.resolve_result_selector(unaffected["query_id"]),
        )
        self.assertEqual(
            [["GRAPH_TABLE"]], store.page(unaffected["query_id"], 0)["rows"]
        )
        self.assertEqual(
            alias["query_id"], store.resolve_result_selector(alias["query_id"])
        )
        self.assertEqual([[42]], store.page(alias["query_id"], 0)["rows"])
        owner._workspaces.replace_result_ids.assert_called_once()

    def test_late_runs_refresh_in_the_same_atom_publication(self):
        owner, store = self.owner, self.store
        owner._workspaces = SimpleNamespace(replace_result_ids=Mock())
        owner._capture = owner._project(
            store, capture=capture_project(self.selection)
        )
        sql = (
            "SELECT ref FROM GRAPH_TABLE(anechoic MATCH (v:Reference) "
            "COLUMNS (v.ref)) WHERE ref = 'AN-S-3'"
        )
        self._write_atom(
            self.selection.control_root / "AN-S-3--new.md",
            "New",
            atom_id="AN-S-3",
        )
        capture = capture_project(self.selection)
        staged, resume = Event(), Event()
        both_leased = Barrier(2)
        attempts = []
        original = owner._stage_atom_capture

        def stage(*args, **kwargs):
            original(*args, **kwargs)
            attempts.append(True)
            staged.set()
            self.assertTrue(resume.wait(8))

        def run():
            with store._result_sessions.lease(store) as session:
                both_leased.wait(8)
                result = session.run(sql)
                store._result_sessions.retain(
                    store, session, result["query_id"]
                )
                return result

        with ThreadPoolExecutor(max_workers=3) as pool:
            with patch.object(owner, "_stage_atom_capture", side_effect=stage):
                writer = pool.submit(
                    owner._publish_atom_capture, store, capture, self.selection
                )
                try:
                    self.assertTrue(staged.wait(8))
                    readers = [pool.submit(run), pool.submit(run)]
                    results = [reader.result(8) for reader in readers]
                    self.assertEqual(
                        [[], []], [result["rows"] for result in results]
                    )
                    self.assertFalse(writer.done())
                finally:
                    resume.set()
                writer.result(8)

        self.assertEqual(2, len(attempts))
        for result in results:
            self.assertEqual(
                [["AN-S-3"]], store.page(result["query_id"], 0)["rows"]
            )
        owner._workspaces.replace_result_ids.assert_called_once()

    def test_atom_result_refresh_failure_rolls_back(self):
        selection, owner, store = self.selection, self.owner, self.store
        owner._workspaces = SimpleNamespace(replace_result_ids=Mock())
        owner._capture = owner._project(
            store, capture=capture_project(selection)
        )
        result = store.run(
            "SELECT reference FROM atoms WHERE reference = 'AN-S-3'"
        )
        self._write_atom(
            selection.control_root / "AN-S-3--new.md", "New", atom_id="AN-S-3"
        )
        updated = capture_project(selection)
        original = store.prepare_result_rebuild

        def fail(*args, **kwargs):
            original(*args, **kwargs)
            raise ValueError("injected result refresh failure")

        with patch.object(store, "prepare_result_rebuild", side_effect=fail):
            with self.assertRaisesRegex(
                ValueError, "injected result refresh failure"
            ):
                owner._publish_atom_capture(store, updated, selection)
        self.assertEqual([], store.page(result["query_id"], 0)["rows"])
        self.assertEqual(
            [],
            store._connection.execute(
                "SELECT reference FROM atoms WHERE reference = 'AN-S-3'"
            ).fetchall(),
        )
        owner._workspaces.replace_result_ids.assert_not_called()

    def test_graph_publication_refreshes_results_and_rolls_back_on_failure(
        self,
    ):
        selection, owner, store = self.selection, self.owner, self.store
        owner._transaction = _transaction
        owner._workspaces = SimpleNamespace(replace_result_ids=Mock())
        owner._capture = owner._project(
            store, capture=capture_project(selection)
        )
        store._connection.execute(
            "CREATE TABLE main.import_nodes (name VARCHAR)"
        )
        store._connection.execute(
            "CREATE TABLE stg.realization_files (name VARCHAR)"
        )
        store._connection.execute(
            "CREATE TABLE mrt.realization_edges (name VARCHAR)"
        )
        role = store.run("SELECT name FROM mrt.realization_edges")
        result = store.run("SELECT name FROM import_nodes ORDER BY name")
        staged_result = store.run("SELECT name FROM stg.realization_files")

        def publish(*args, **kwargs):
            store._connection.execute(
                "INSERT INTO main.import_nodes VALUES ('new')"
            )
            store._connection.execute(
                "INSERT INTO stg.realization_files VALUES ('new')"
            )
            store._connection.execute(
                "INSERT INTO mrt.realization_edges VALUES ('new')"
            )
            return None

        target = (
            "FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime."
            "native_query_projection.realization_projection.publish"
        )
        with patch(target, side_effect=publish):
            owner._publish_watched_graph(store, {}, False)
            self.assertEqual(
                [["new"]], store.page(result["query_id"], 0)["rows"]
            )
            self.assertEqual(
                [["new"]], store.page(staged_result["query_id"], 0)["rows"]
            )
            self.assertEqual(
                [["new"]], store.page(role["query_id"], 0)["rows"]
            )
            original = store.prepare_result_rebuild

            def fail(*args, **kwargs):
                original(*args, **kwargs)
                raise ValueError("injected graph result failure")

            with patch.object(
                store, "prepare_result_rebuild", side_effect=fail
            ):
                with self.assertRaisesRegex(
                    ValueError, "injected graph result"
                ):
                    owner._publish_watched_graph(store, {}, False)
        self.assertEqual([["new"]], store.page(result["query_id"], 0)["rows"])
        self.assertEqual(
            [["new"]], store.page(staged_result["query_id"], 0)["rows"]
        )
        self.assertEqual(
            [("new",)],
            store._connection.execute("SELECT * FROM import_nodes").fetchall(),
        )
