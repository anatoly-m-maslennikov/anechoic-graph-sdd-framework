"""Deterministic C221 binding and C209 failure translation controls."""

from threading import RLock
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock

from ENGINE_STUDIO_C200.API_BACKEND_C206.IWE_CONSOLE_SERVICES_C221.query_run__shared import (
    QueryPort,
    query_run,
)
from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    DatabaseCallError,
    DatabaseNotDispatched,
    DatabaseUnavailable,
)
from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.read_only.read_only__shared import (
    BoundReadAdapter,
    ReadOutcome,
)


class BoundReadAdapterTests(TestCase):
    def setUp(self):
        self.adapter = Mock()
        self.handle = object()
        self.context = object()
        self.reader = BoundReadAdapter(
            self.adapter, self.handle, self.context
        )

    def test_binding_retains_open_handle_and_issued_context(self):
        data = {"column_names": ["n"], "rows": [[1]]}
        self.adapter.read_sql.return_value = {
            "invocation_id": "exchange",
            "data": data,
        }

        self.assertEqual(self.reader.read("exchange", "SELECT 1"), ReadOutcome(data))
        self.adapter.read_sql.assert_called_once_with(
            self.handle, "exchange", "SELECT 1", context=self.context
        )

    def test_call_failures_preserve_c221_classification(self):
        cases = (
            ("other", "invalid_input", {}, "outcome_unknown"),
            ("exchange", "invalid_input", {}, "sql"),
            ("exchange", "read_failed", {"statement_index": 0}, "sql"),
            (
                "exchange",
                "read_failed",
                {"statement_index": 1},
                "outcome_unknown",
            ),
            (
                "exchange",
                "database_unavailable",
                {},
                "io",
            ),
            (
                "exchange",
                "database_grant_denied",
                {},
                "io",
            ),
            ("exchange", "other", {}, "outcome_unknown"),
        )
        for received, code, details, expected in cases:
            with self.subTest(code=code, details=details, received=received):
                self.adapter.read_sql.side_effect = DatabaseCallError(
                    {
                        "invocation_id": received,
                        "error": {"code": code, **details},
                    }
                )
                self.assertEqual(
                    self.reader.read("exchange", "SELECT 1"),
                    ReadOutcome(failure=expected),
                )

    def test_transport_and_malformed_receipts_are_not_successes(self):
        for failure, expected in (
            (DatabaseNotDispatched(), "io"),
            (DatabaseUnavailable(), "outcome_unknown"),
        ):
            with self.subTest(failure=type(failure).__name__):
                self.adapter.read_sql.side_effect = failure
                self.assertEqual(
                    self.reader.read("exchange", "SELECT 1"),
                    ReadOutcome(failure=expected),
                )

        for reply in (
            None,
            {},
            {"invocation_id": "other", "data": {}},
            {"invocation_id": "exchange"},
        ):
            with self.subTest(reply=reply):
                self.adapter.read_sql.side_effect = None
                self.adapter.read_sql.return_value = reply
                self.assertEqual(
                    self.reader.read("exchange", "SELECT 1"),
                    ReadOutcome(failure="outcome_unknown"),
                )


class QueryPortTests(TestCase):
    def make_port(self, outcome):
        owner = SimpleNamespace(_lifecycle=RLock(), readiness=object())
        return QueryPort(owner, lambda _exchange, _sql: outcome)

    def test_structural_outcome_keeps_inline_success_shape(self):
        outcome = SimpleNamespace(
            data={"column_names": ["n"], "rows": [[1]]}, failure=None
        )
        status, body = self.make_port(outcome).invoke(
            "exchange", {"sql": "SELECT 1"}
        )

        self.assertEqual(status, 200)
        self.assertEqual(
            body,
            {
                "exchange_id": "exchange",
                "result": {
                    "query_id": "exchange",
                    "columns": [
                        {"name": "n", "type": "unknown", "has_values": True}
                    ],
                    "column_count": 1,
                    "rows": [[1]],
                    "row_count": 1,
                    "source_row_count": 1,
                    "offset": 0,
                    "page_size": 1,
                    "has_more": False,
                },
            },
        )

    def test_failure_and_malformed_outcomes_keep_public_statuses(self):
        cases = (
            (SimpleNamespace(failure="sql"), 422, "sql"),
            (SimpleNamespace(failure="io"), 503, "io"),
            (SimpleNamespace(failure="outcome_unknown"), 502, "outcome_unknown"),
            (SimpleNamespace(failure="unexpected"), 502, "outcome_unknown"),
            (object(), 502, "outcome_unknown"),
        )
        for outcome, status, error in cases:
            with self.subTest(outcome=outcome):
                received_status, body = self.make_port(outcome).invoke(
                    "exchange", {"sql": "SELECT 1"}
                )
                self.assertEqual(received_status, status)
                self.assertEqual(body["error"], error)
                self.assertEqual(body["exchange_id"], "exchange")
                self.assertIsInstance(body["trace_id"], str)

    def test_c221_still_refuses_invalid_arguments_before_dispatch(self):
        read = Mock()
        with self.assertRaisesRegex(ValueError, "Expected nonempty SQL"):
            query_run(read, "exchange", {"sql": "\t"})
        read.assert_not_called()
