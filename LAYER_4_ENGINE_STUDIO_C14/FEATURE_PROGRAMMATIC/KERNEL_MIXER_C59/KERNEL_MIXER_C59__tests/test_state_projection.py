"""Check native state findings publication and rebuild dependencies."""

from unittest.mock import NonCallableMock

from unittest import TestCase

import duckdb
from ..kernel_query.query_database.query_database__shared import (
    boundary_tables,
    query_schema,
)
from ..kernel_runtime.kernel_runtime__shared import native_query_rebuild
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    CALL_SITES,
)

from .KERNEL_MIXER_C59__tests__shared import state_finding_row


class StateProjectionTests(TestCase):
    def test_pending_state_is_not_exposed_as_an_empty_result(self):
        connection = duckdb.connect(":memory:")
        self.addCleanup(connection.close)
        previous = state_finding_row("old.py", "old", 1, "unresolved")
        boundary_tables.replace_boundaries(connection, ([], [], [previous]))
        boundary_tables.replace_boundaries(connection, ([], [], None))
        with self.assertRaises(duckdb.CatalogException):
            connection.execute("SELECT * FROM main.state_effect_findings")
        self.assertEqual(
            [("pending",)],
            connection.execute(
                "SELECT status FROM int.state_effect_findings"
            ).fetchall(),
        )
        current = state_finding_row("new.py", "new", 1, "unresolved")
        boundary_tables.publish_state(connection, [current])
        self.assertEqual(
            [current],
            connection.execute(
                "SELECT * FROM state_effect_findings"
            ).fetchall(),
        )

    def test_publication_rebuild_rollback_and_removal(self):
        connection = duckdb.connect(":memory:")
        self.addCleanup(connection.close)
        row = state_finding_row(
            "src/a.py", "<module>", 1, "unresolved", detail="Lean unavailable"
        )
        connection.execute("BEGIN")
        boundary_tables.replace_boundaries(connection, ([], [], [row]))
        connection.execute("COMMIT")
        self.assertEqual(
            [row],
            connection.execute(
                "SELECT * FROM state_effect_findings"
            ).fetchall(),
        )
        schema = query_schema.public_schema(
            connection,
            NonCallableMock(spec_set=["status_names"], status_names=[]),
        )
        self.assertIn("state_effect_findings", schema["tables"])

        self._assert_rebuild_scope()

        connection.execute("BEGIN")
        boundary_tables.replace_boundaries(connection, ([], [], []))
        connection.execute("ROLLBACK")
        self.assertEqual(
            [row],
            connection.execute(
                "SELECT * FROM state_effect_findings"
            ).fetchall(),
        )
        boundary_tables.remove_boundaries(connection)
        self.assertNotIn(
            "state_effect_findings",
            query_schema.public_schema(
                connection,
                NonCallableMock(spec_set=["status_names"], status_names=[]),
            )["tables"],
        )

    def test_call_sites_follow_boundary_publication(self):
        connection = duckdb.connect(":memory:")
        self.addCleanup(connection.close)
        calls = CALL_SITES.validate_python(
            [
                [
                    "call:1",
                    "unit:a",
                    "interface:C71.query",
                    "a.py",
                    1,
                    0,
                    "client.query",
                    "ipc",
                    "resolved",
                    "C59",
                    "C59",
                    "C71",
                    "C71",
                    "query",
                ],
                [
                    "call:2",
                    "unit:a",
                    None,
                    "a.py",
                    2,
                    4,
                    "callback",
                    "in_process",
                    "unresolved",
                    "C59",
                    "C59",
                    None,
                    None,
                    None,
                ],
            ]
        )
        boundary_tables.replace_boundaries(
            connection, ([], [], []), call_sites=calls
        )
        self.assertEqual(
            calls,
            connection.execute(
                "SELECT * FROM call_sites ORDER BY occurrence_key"
            ).fetchall(),
        )
        schema = query_schema.public_schema(
            connection,
            NonCallableMock(spec_set=["status_names"], status_names=[]),
        )
        self.assertIn("call_sites", schema["tables"])
        self._assert_rebuild_scope("call_sites")

        connection.execute("BEGIN")
        boundary_tables.replace_boundaries(
            connection, ([], [], []), call_sites=[]
        )
        self.assertEqual(
            0,
            connection.execute("SELECT count(*) FROM call_sites").fetchone()[
                0
            ],
        )
        connection.execute("ROLLBACK")
        self.assertEqual(
            calls,
            connection.execute(
                "SELECT * FROM call_sites ORDER BY occurrence_key"
            ).fetchall(),
        )
        boundary_tables.remove_boundaries(connection)
        self.assertNotIn(
            "call_sites",
            query_schema.public_schema(
                connection,
                NonCallableMock(spec_set=["status_names"], status_names=[]),
            )["tables"],
        )

    def _assert_rebuild_scope(self, name="state_effect_findings"):
        rebuild = native_query_rebuild.NativeQueryRebuild()
        rebuild._realization_options = ()
        store = NonCallableMock(
            spec_set=["_projection"],
            _projection=NonCallableMock(
                spec_set=["graph"],
                graph=NonCallableMock(spec_set=["tables"], tables={}),
            ),
        )
        table, scope, dependencies = rebuild._rebuild_scope(store, name)
        self.assertEqual((table, scope), (name, "realization"))
        self.assertIn(name, dependencies)
