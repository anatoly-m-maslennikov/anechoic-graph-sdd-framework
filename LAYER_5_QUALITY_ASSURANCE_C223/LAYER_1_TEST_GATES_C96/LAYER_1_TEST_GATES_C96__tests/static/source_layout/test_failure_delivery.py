"""Verify delivery of explicit errors and process exit codes."""

import ast

from LAYER_1_TEST_GATES_C96.failure_delivery import (
    failure_delivery__shared as delivery,
)
from LAYER_1_TEST_GATES_C96.LAYER_1_TEST_GATES_C96__tests.static.source_layout.failure_path_fixture import (
    FailurePathFixture,
    call,
)


class FailureDeliveryTests(FailurePathFixture):
    def test_constructed_error_must_reach_the_endpoint_return(self):
        source = """\
def invoke():
    try:
        write()
    except Exception:
        error = failure()
        return error
"""
        calls = [
            call("invoke", "write", "observe", may_raise=True),
            call("invoke", "failure", "report_error"),
        ]
        self.assertEqual("pass", self.scan(source, calls)["status"])
        ignored = self.scan(
            source.replace("return error", "return None"), calls
        )
        self.assertEqual("violation", ignored["status"])

    def test_delivery_checks_effects_of_the_reply_that_reaches_the_caller(
        self,
    ):
        source = """\
def invoke():
    try:
        write()
        read()
    except Exception:
        ordinary = failure()
        partial = confirmed()
        return partial
"""
        calls = [
            call("invoke", "write", "attempt", intent="write A", commits=True),
            call("invoke", "read", "observe", may_raise=True),
            call("invoke", "failure", "report_error"),
            call("invoke", "confirmed", "report_partial"),
        ]
        self.assertEqual("pass", self.scan(source, calls)["status"])
        hidden = self.scan(
            source.replace("return partial", "return ordinary"), calls
        )
        self.assertEqual("violation", hidden["status"])

    def test_process_exit_is_checked_at_the_system_exit_handoff(self):
        entry = """\
def invoke():
    try:
        write()
    except Exception:
        return 2
    return 0
"""
        caller = (
            '\nif __name__ == "__main__":\n    raise SystemExit(invoke())\n'
        )
        operations = [call("invoke", "write", "observe", may_raise=True)]
        self.assertEqual(
            "pass",
            self.scan(entry + caller, operations, delivery="process_exit")[
                "status"
            ],
        )
        self.assertEqual(
            "unverified",
            self.scan(entry, operations, delivery="process_exit")["status"],
        )
        self.assertEqual(
            "violation",
            self.scan(
                entry.replace("return 2", "return 0") + caller,
                operations,
                delivery="process_exit",
            )["status"],
        )

    def test_process_evidence_excludes_unbound_or_shadowed_exit(self):
        code = """\
def main():
    try:
        work()
    except Exception:
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
"""
        row = {
            "line": 5,
            "column": 9,
            "rule": "fallback_after_exception",
            "priority": "warning",
        }
        delivery.process_exit.evidence(ast.parse(code), [row])
        self.assertEqual("review", row["priority"])
        self.assertEqual(
            "status 1 reaches SystemExit at line 8", row["delivery"]
        )
        self.assertEqual(
            {},
            delivery.process_exit.entries(
                ast.parse(code + "\nSystemExit = custom_exit\n")
            ),
        )
