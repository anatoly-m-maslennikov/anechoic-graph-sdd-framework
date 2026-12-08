"""Verify failure-path policy for Python Code Units."""

from LAYER_1_TEST_GATES_C96.LAYER_1_TEST_GATES_C96__tests.static.source_layout.failure_path_fixture import (
    FailurePathFixture,
    call,
)


class FailurePathTests(FailurePathFixture):
    def test_failed_attempt_with_native_abort_and_explicit_error(self):
        row = self.scan(
            """\
def invoke():
    try:
        write()
    except Exception:
        abort()
        return failure()
""",
            [
                call(
                    "invoke",
                    "write",
                    "attempt",
                    intent="publish A",
                    may_raise=True,
                ),
                call("invoke", "abort", "native_abort"),
                call("invoke", "failure", "report_error"),
            ],
        )
        self.assertEqual("pass", row["status"])

    def test_detects_retry_in_loop_and_unreported_failure(self):
        row = self.scan(
            """\
def send():
    write()

def invoke():
    while True:
        try:
            send()
            break
        except Exception:
            continue
""",
            [
                call(
                    "send",
                    "write",
                    "attempt",
                    intent="publish A",
                    may_raise=True,
                )
            ],
        )
        self.assertEqual("violation", row["status"])
        self.assertEqual(
            {"automatic_retry", "error_handling"},
            {issue["rule"] for issue in row["violations"]},
        )
        self.assertTrue(row["unverified"])

    def test_custom_undo_is_detected_even_when_the_reply_is_explicit(self):
        row = self.scan(
            """\
def invoke():
    try:
        write()
        inspect()
    except Exception:
        restore()
        return failure()
""",
            [
                call("invoke", "write", "attempt", intent="publish A"),
                call("invoke", "inspect", "observe", may_raise=True),
                call("invoke", "restore", "custom_undo"),
                call("invoke", "failure", "report_error"),
            ],
        )
        self.assertEqual(
            ["custom_rollback"],
            [issue["rule"] for issue in row["violations"]],
        )

    def test_ordinary_error_misreports_a_lost_write_reply(self):
        row = self.scan(
            """\
def invoke():
    try:
        write()
    except Exception:
        return failure()
""",
            [
                call(
                    "invoke",
                    "write",
                    "attempt",
                    intent="publish A",
                    may_lose_reply=True,
                ),
                call("invoke", "failure", "report_error"),
            ],
        )
        self.assertEqual("violation", row["status"])
        self.assertIn(
            "incorrect effect certainty", row["violations"][0]["location"]
        )

    def test_unresolved_call_and_discarded_helper_error_differ(self):
        for statement, expected in (
            ("callback()", "unverified"),
            ("helper()", "violation"),
        ):
            with self.subTest(statement=statement):
                row = self.scan(
                    "def helper():\n    return failure()\n\n"
                    f"def invoke():\n    {statement}\n",
                    [call("helper", "failure", "report_error")],
                )
                self.assertEqual(expected, row["status"])

    def test_failure_after_commit_reports_partial_and_rejects_replay(self):
        source = """\
def invoke():
    try:
        write()
        inspect()
    except Exception:
        return partial()
"""
        operations = [
            call(
                "invoke", "write", "attempt", intent="publish A", commits=True
            ),
            call("invoke", "inspect", "observe", may_raise=True),
            call("invoke", "partial", "report_partial"),
        ]
        self.assertEqual("pass", self.scan(source, operations)["status"])
        replay = source.replace(
            "return partial()", "write()\n        return partial()"
        )
        self.assertEqual(
            ["automatic_retry"],
            [
                issue["rule"]
                for issue in self.scan(replay, operations)["violations"]
            ],
        )
        ordinary = operations[:-1] + [
            call("invoke", "partial", "report_error")
        ]
        self.assertEqual(
            ["error_handling"],
            [
                issue["rule"]
                for issue in self.scan(source, ordinary)["violations"]
            ],
        )

    def test_distinct_operation_intents_are_separate(self):
        row = self.scan(
            """\
def invoke():
    try:
        write_a()
    except Exception:
        write_b()
        return failure()
""",
            [
                call(
                    "invoke",
                    "write_a",
                    "attempt",
                    intent="publish A",
                    may_raise=True,
                ),
                call("invoke", "write_b", "attempt", intent="publish B"),
                call("invoke", "failure", "report_error"),
            ],
        )
        self.assertEqual("pass", row["status"])
