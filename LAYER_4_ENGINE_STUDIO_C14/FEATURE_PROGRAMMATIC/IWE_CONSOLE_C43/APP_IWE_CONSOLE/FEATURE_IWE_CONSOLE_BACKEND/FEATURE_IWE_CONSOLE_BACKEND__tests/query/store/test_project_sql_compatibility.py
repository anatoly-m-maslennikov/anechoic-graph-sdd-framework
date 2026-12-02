"""Keep existing SQL and Result identities through a Project database reopen."""

import json
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.FEATURE_IWE_CONSOLE_BACKEND__tests.query.query_store_test_support import (
    QueryStore,
    QueryStoreFixture,
    extension_directory,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.archive_catalog import (
    ArchiveCatalog,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.saved_queries import SavedQueryStore

_EXTENSIONS = extension_directory(Path(__file__).resolve().parents[8])
_LEGACY_OBJECTS = [
    [".", "package", None],
    ["src", "package", "."],
    ["src/module.py", "module", "src"],
]
_LEGACY_QUERY = (
    'SELECT path, kind, container_path FROM "main"."implementation_objects" '
    "ORDER BY path"
)
_GRAPH_QUERY = (
    "FROM GRAPH_TABLE (anechoic "
    "MATCH (a:Reference)-[e:OWNS]->(b:Reference) "
    "COLUMNS (a.kind AS source_kind, a.ref AS source_ref, "
    "b.kind AS target_kind, b.ref AS target_ref))"
)


class ProjectSQLCompatibilityTest(QueryStoreFixture, unittest.TestCase):
    def setUp(self) -> None:
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.database = Path(temporary.name).resolve() / "project.duckdb"

    def tearDown(self) -> None:
        pass

    def test_old_file_keeps_legacy_reads_and_stable_result_table(self) -> None:
        bookmark = {
            "saved_query_id": "01940000-0002-7000-8000-000000000003",
            "kind": "query",
            "sql": _LEGACY_QUERY,
            "saved_at": "2026-12-01T00:00:00+00:00",
        }
        with closing(self._open_store()) as old:
            old.replace(
                [self.atom("A")],
                [
                    self.scope(
                        "A",
                        [self.edge("Scope Unit", "A", "Atom", "A", "OWNS")],
                    )
                ],
            )
            old._connection.execute(
                "CREATE TABLE main.implementation_objects "
                "(path VARCHAR PRIMARY KEY, kind VARCHAR, container_path VARCHAR)"
            )
            old._connection.executemany(
                "INSERT INTO main.implementation_objects VALUES (?, ?, ?)",
                _LEGACY_OBJECTS,
            )
            old._connection.execute(
                "CREATE TABLE main.work_journal "
                "(record_id VARCHAR PRIMARY KEY, position BIGINT NOT NULL, "
                "author VARCHAR NOT NULL, local_date VARCHAR NOT NULL, "
                "event JSON NOT NULL)"
            )
            old._connection.execute(
                "INSERT INTO main.work_journal VALUES (?, ?, ?, ?, ?)",
                [
                    "saved",
                    7,
                    "workbench-saved-items",
                    "2026-12-01",
                    json.dumps(bookmark),
                ],
            )
            expected_journal = old.run("SELECT * FROM main.work_journal")[
                "rows"
            ]
            expected = self._legacy_readback(old)

        with closing(self._open_store(self.database)) as reopened:
            self.assertEqual(expected, self._legacy_readback(reopened))
            for name in ("main.work_journal", '"ops"."work_journal"'):
                self.assertEqual(
                    expected_journal,
                    reopened.run(f"SELECT * FROM {name}")["rows"],
                )
            bookmarks = SavedQueryStore(
                self.database.parent,
                journal_root="journal",
                journal_mode="duckdb",
                read_journal_events=reopened.work_journal_events,
            )
            loaded = bookmarks.load(bookmark["saved_query_id"])
            self.assertEqual(bookmark, loaded)
            self._assert_result_rebuild(reopened, loaded["sql"])

    def test_retained_role_tables_are_moved_on_reopen(self) -> None:
        roles = {
            "components": ("mrt.components", "component_id"),
            "component_seeds": ("mrt.component_seeds", "seed_id"),
            "component_metrics": ("biz.component_metrics", "component_id"),
            "package_audit": ("int.package_audit", "package_key"),
            "implementation_rmedo": ("int.spec_bind_entries", "owner_path"),
        }
        with closing(self._open_store()) as old:
            for name, (_, column) in roles.items():
                columns = f"{column} VARCHAR"
                if name == "package_audit":
                    columns += ", relative_path VARCHAR DEFAULT 'src'"
                old._connection.execute(
                    f"CREATE TABLE main.{name} ({columns})"
                )
                old._connection.execute(
                    f"INSERT INTO main.{name} ({column}) VALUES ('retained')"
                )

        for _ in range(2):
            with closing(self._open_store()) as reopened:
                tables = reopened.schema()["tables"]
                for name, (qualified, column) in roles.items():
                    readback = reopened.run(
                        f"SELECT {column} FROM {qualified}"
                    )
                    self.assertEqual([["retained"]], readback["rows"])
                    alias = reopened.run(f"SELECT {column} FROM main.{name}")
                    self.assertEqual(readback["columns"], alias["columns"])
                    self.assertEqual(readback["rows"], alias["rows"])
                    if not qualified.startswith("int."):
                        self.assertEqual(tables[qualified], tables[name])
                self.assertEqual(
                    [["retained", "src"]],
                    reopened.run("SELECT * FROM mrt.packages")["rows"],
                )

    def test_archive_allocation_retains_aliases_on_reopen(self):
        with closing(self._open_store(native=False)) as old:
            old._connection.execute(
                "CREATE TABLE main.archive_version_max (atom_id VARCHAR, max_version VARCHAR)"
            )
            old._connection.execute(
                "INSERT INTO main.archive_version_max VALUES ('AN-T-7', '11')"
            )

        with closing(self._open_store(native=False)) as reopened:
            self.assertEqual(
                [["AN-T-7", "11"]],
                reopened.run("SELECT * FROM int.archive_version_max")["rows"],
            )
            root = self.database.parent
            archive = ArchiveCatalog(
                reopened._connection, reopened._lock, root
            )
            for version in ("9", "12"):
                archive.remember(
                    root / f"AN-T-7@{version}.md",
                    ("AN-T-7", "T", "7"),
                    version,
                    True,
                )
            archive.refresh_summaries()
            reopened.replace([self.atom("A")], [])
            for schema in ("main", "int"):
                self.assertEqual(
                    [["AN-T-7", "12"]],
                    reopened.run(
                        f"SELECT * FROM {schema}.archive_version_max"
                    )["rows"],
                )
                self.assertEqual(
                    [["T", "7"]],
                    reopened.run(f"SELECT * FROM {schema}.archive_role_max")[
                        "rows"
                    ],
                )
                self.assertEqual(
                    [["AN-T-7", "12"]],
                    reopened.run(
                        f"SELECT * FROM {schema}.atom_version_max WHERE atom_id = 'AN-T-7'"
                    )["rows"],
                )

    def test_observations_rebuild_without_resetting_the_failure_ledger(self):
        with duckdb.connect(str(self.database)) as old:
            old.execute("CREATE TABLE main.live_runs (run_id VARCHAR)")
            old.execute("INSERT INTO main.live_runs VALUES ('old')")
            old.execute("CREATE SCHEMA ops")
            old.execute(
                "CREATE TABLE ops.runtime_diagnostics (operation VARCHAR PRIMARY KEY)"
            )
            old.execute(
                "INSERT INTO ops.runtime_diagnostics VALUES ('atom_publication')"
            )

        with closing(self._open_store()) as store:
            self.assertEqual(
                [], store.run("SELECT * FROM main.live_runs")["rows"]
            )
            store.set_live_runs(
                [
                    {
                        "run_id": "new",
                        "session_id": "session",
                        "tool": "query",
                        "status": "ready",
                    }
                ]
            )
            store.set_runtime_diagnostics(
                [{"name": "query", "outcome": "ok", "project_prefix": "AN"}]
            )
            for old, new, field in (
                ("live_runs", "live_runs", "run_id"),
                ("runtime_diagnostics", "runtime_observations", "name"),
            ):
                old_read = store.run(f"SELECT {field} FROM main.{old}")
                new_read = store.run(f"SELECT {field} FROM ops.{new}")
                self.assertEqual(old_read["columns"], new_read["columns"])
                self.assertEqual(old_read["rows"], new_read["rows"])
                self.assertEqual(1, new_read["row_count"])

        with closing(self._open_store()) as store:
            self.assertEqual(
                [], store.run("SELECT * FROM ops.live_runs")["rows"]
            )
            self.assertEqual(
                [], store.run("SELECT * FROM ops.runtime_observations")["rows"]
            )
            self.assertEqual(
                [["atom_publication"]],
                store.run("SELECT operation FROM ops.runtime_diagnostics")[
                    "rows"
                ],
            )

    def test_atom_roles_keep_legacy_schema_and_delta_parity(self):
        with closing(self._open_store()) as store:
            ticket = self.atom("AN-T-1", body="## Summary\n\nFirst\n")
            spec = self.atom("AN-S-2")
            store.replace([ticket, spec], [])
            edited = self.atom("AN-T-1", body="## Summary\n\nSecond\n")
            edited["version"] = 2
            edited["header_json"]["version"] = 2
            self.assertTrue(
                store.apply([edited, spec], [], relation_types=set())
            )
            queries = (
                "SELECT * FROM main.atoms ORDER BY reference",
                "SELECT * FROM mrt.atoms ORDER BY carrier_key",
                "SELECT * FROM mrt.tickets",
            )
            delta = [store.run(sql)["rows"] for sql in queries]
            self.assertEqual(2, len(delta[1]))
            self.assertEqual(1, len(delta[2]))
            fields = [
                column["name"]
                for column in store.schema()["tables"]["mrt.atoms"]
            ]
            self.assertTrue(
                {"relative_path", "filename", "reference", "hash"}.isdisjoint(
                    fields
                )
            )
            store.replace([edited, spec], [])
            self.assertEqual(
                delta, [store.run(sql)["rows"] for sql in queries]
            )

    def test_old_atom_table_keeps_order_and_rows_after_role_migration(self):
        with duckdb.connect(str(self.database)) as old:
            old.execute("""
                CREATE TABLE main.atoms (
                    relative_path VARCHAR NOT NULL, filename VARCHAR NOT NULL,
                    status_group VARCHAR NOT NULL, reference VARCHAR,
                    "header.relations" JSON NOT NULL, hash VARCHAR NOT NULL,
                    PRIMARY KEY (relative_path, filename)
                )
            """)
            old.execute(
                "INSERT INTO main.atoms VALUES ('é', 't.md', 'Current', 'AN-T-1', '{}', 'hash')"
            )
            expected = old.execute("SELECT * FROM main.atoms").fetchall()
            fields = [c[0] for c in old.description]

        with closing(self._open_store()) as store:
            result = store.run("SELECT * FROM main.atoms")
            self.assertEqual([list(row) for row in expected], result["rows"])
            self.assertEqual(fields, [c["name"] for c in result["columns"]])
            self.assertEqual(
                [["AN-T-1"]],
                store.run(
                    "SELECT reference FROM int.atom_projection_carriers "
                    "JOIN mrt.tickets USING (carrier_key)"
                )["rows"],
            )

    def _open_store(self, journal_path=None, *, native=True):
        return QueryStore(
            extension_directory=_EXTENSIONS,
            database_path=self.database,
            native=native,
            journal_path=journal_path,
            journal_disk=journal_path is not None,
        )

    def _legacy_readback(self, store):
        scope = store.run("SELECT * FROM scope_units")
        self.assertEqual(1, scope["row_count"])
        for name in ("main.scope_units", '"main"."scope_units"'):
            readback = store.run(f"SELECT * FROM {name}")
            self.assertEqual(scope["columns"], readback["columns"])
            self.assertEqual(scope["rows"], readback["rows"])
        objects = store.run(_LEGACY_QUERY)
        self.assertEqual(_LEGACY_OBJECTS, objects["rows"])
        for name in ("implementation_objects", "main.implementation_objects"):
            readback = store.run(
                f"SELECT path, kind, container_path FROM {name} ORDER BY path"
            )
            self.assertEqual(objects["columns"], readback["columns"])
            self.assertEqual(_LEGACY_OBJECTS, readback["rows"])
        self.assertEqual(
            store.run("SELECT * FROM main.relations ORDER BY ALL")["rows"],
            store.run("SELECT * FROM mrt.atom_graph_relations ORDER BY ALL")[
                "rows"
            ],
        )
        graph = store.run(_GRAPH_QUERY)
        self.assertEqual([["Scope Unit", "A", "Atom", "A"]], graph["rows"])
        return (
            scope["columns"],
            scope["rows"],
            objects["columns"],
            graph["rows"],
        )

    def _assert_result_rebuild(self, store, sql):
        initial = store.run(sql, page_size=1)
        result_id = initial["query_id"]
        selector = f"workbench_results.query_{result_id}"
        self.assertEqual(_LEGACY_OBJECTS[:1], initial["rows"])
        self.assertEqual(
            _LEGACY_OBJECTS[1:2],
            store.page(result_id, offset=1, page_size=1)["rows"],
        )
        store._connection.execute("BEGIN")
        staged = store.prepare_result_rebuild(selector)
        store._connection.execute("COMMIT")
        new_id = store.commit_result_rebuild(staged)[result_id]["query_id"]
        self.assertNotEqual(result_id, new_id)
        self.assertEqual(new_id, store.resolve_result_selector(selector))
        self.assertEqual(_LEGACY_OBJECTS, store.page(new_id, 0)["rows"])
