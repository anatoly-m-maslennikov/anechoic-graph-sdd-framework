"""Check native state findings publication and rebuild dependencies."""

from unittest.mock import NonCallableMock

from contextlib import redirect_stderr
from io import StringIO
from unittest import TestCase

import duckdb
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__shared import (
    NativeQueryRebuild,
    _report,
    public_schema,
    remove_boundaries,
    replace_boundaries,
)
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    CALL_SITES,
)

from .KERNEL_MIXER_C59__tests__shared import state_finding_row


class StateProjectionTests(TestCase):
    def test_publication_rebuild_rollback_and_removal(self):
        connection = duckdb.connect(":memory:")
        self.addCleanup(connection.close)
        row = state_finding_row(
            "src/a.py", "<module>", 1, "unresolved", detail="Lean unavailable"
        )
        connection.execute("BEGIN")
        replace_boundaries(connection, ([], [], [row]))
        connection.execute("COMMIT")
        self.assertEqual(
            [row],
            connection.execute(
                "SELECT * FROM state_effect_findings"
            ).fetchall(),
        )
        schema = public_schema(
            connection,
            NonCallableMock(spec_set=["status_names"], status_names=[]),
        )
        self.assertIn("state_effect_findings", schema["tables"])

        self._assert_rebuild_scope()

        connection.execute("BEGIN")
        replace_boundaries(connection, ([], [], []))
        connection.execute("ROLLBACK")
        self.assertEqual(
            [row],
            connection.execute(
                "SELECT * FROM state_effect_findings"
            ).fetchall(),
        )
        remove_boundaries(connection)
        self.assertNotIn(
            "state_effect_findings",
            public_schema(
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
        replace_boundaries(connection, ([], [], []), call_sites=calls)
        self.assertEqual(
            calls,
            connection.execute(
                "SELECT * FROM call_sites ORDER BY occurrence_key"
            ).fetchall(),
        )
        schema = public_schema(
            connection,
            NonCallableMock(spec_set=["status_names"], status_names=[]),
        )
        self.assertIn("call_sites", schema["tables"])
        self._assert_rebuild_scope("call_sites")

        connection.execute("BEGIN")
        replace_boundaries(connection, ([], [], []), call_sites=[])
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
        remove_boundaries(connection)
        self.assertNotIn(
            "call_sites",
            public_schema(
                connection,
                NonCallableMock(spec_set=["status_names"], status_names=[]),
            )["tables"],
        )

    def _assert_rebuild_scope(self, name="state_effect_findings"):
        rebuild = NativeQueryRebuild()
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

    def test_lint_reports_denied_and_silent_actions(self):
        path = "src/effects.py"
        rows = [
            state_finding_row(
                path,
                "action",
                1,
                "deadEnd",
                witness="REQUEST_CTX",
                dead_end=True,
            ),
            state_finding_row(
                path,
                "action",
                2,
                "hasEffects",
                violations=(
                    '[{"line": 2, "kind": "write", "name": "REQUEST_CTX"}]'
                ),
            ),
            state_finding_row(path, "declared", 3, "declaredNoOp"),
        ]
        errors = StringIO()
        with redirect_stderr(errors):
            self.assertEqual(1, _report(rows))
        self.assertIn("silent state action action", errors.getvalue())
        self.assertIn("state write denied", errors.getvalue())
        self.assertNotIn("declared", errors.getvalue())
