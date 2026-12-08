"""Verify how Python callers handle failure and absence results."""

from LAYER_1_TEST_GATES_C96.LAYER_1_TEST_GATES_C96__tests.static.source_layout.failure_path_fixture import (
    FailurePathFixture,
    call,
)


class FailureResultTests(FailurePathFixture):
    def test_absence_and_failure_sharing_none_have_different_obligations(self):
        source = """\
def invoke():
    value = capture()
    if value is None:
        return "incompatible"
    return value
"""
        absence = {"absence_result": "none"}
        clean = self.scan(
            source, [call("invoke", "capture", "observe", **absence)]
        )
        self.assertEqual("pass", clean["status"])
        mixed = self.scan(
            source,
            [
                call(
                    "invoke",
                    "capture",
                    "observe",
                    failure_result="none",
                    **absence,
                ),
            ],
        )
        self.assertEqual("violation", mixed["status"])
        self.assertIn(
            "returns a failure result", mixed["violations"][0]["location"]
        )

    def test_caller_reports_a_false_failure_returned_by_a_helper(self):
        row = self.scan(
            """\
def read():
    return request()

def invoke():
    value = read()
    if value is not False:
        return value
    return failure()
""",
            [
                call("read", "request", "observe", failure_result="false"),
                call("invoke", "failure", "report_error"),
            ],
        )
        self.assertEqual("pass", row["status"])

    def test_returned_failure_can_trigger_an_automatic_retry(self):
        row = self.scan(
            """\
def invoke():
    value = write()
    if value is None:
        write()
        return failure()
    return value
""",
            [
                call(
                    "invoke",
                    "write",
                    "attempt",
                    intent="publish A",
                    failure_result="none",
                ),
                call("invoke", "failure", "report_error"),
            ],
        )
        self.assertEqual(
            ["automatic_retry"], [issue["rule"] for issue in row["violations"]]
        )

    def test_helper_default_after_failure_is_only_handled_at_the_endpoint(
        self,
    ):
        source = """\
def read():
    try:
        return fetch()
    except Exception:
        return None

def invoke():
    value = read()
    if value is None:
        return failure()
    return value
"""
        operations = [
            call(
                "read",
                "fetch",
                "observe",
                may_raise=True,
                absence_result="none",
            ),
            call("invoke", "failure", "report_error"),
        ]
        handled = self.scan(source, operations)
        self.assertEqual("pass", handled["status"])
        hidden = self.scan(
            source.replace("return failure()", 'return "cache miss"'),
            operations[:-1],
        )
        self.assertEqual("error_handling", hidden["violations"][0]["rule"])

    def test_bound_helper_receives_a_tracked_result_as_a_named_argument(self):
        source = """\
def handle(*, value):
    if value is None:
        return failure()
    return value

def invoke():
    result = fetch()
    return handle(value=result)
"""
        operations = [
            call("invoke", "fetch", "observe", failure_result="none"),
            call("handle", "failure", "report_error"),
        ]
        self.assertEqual("pass", self.scan(source, operations)["status"])
        nested = source.replace(
            "result = fetch()\n    return handle(value=result)",
            "return handle(value=fetch())",
        )
        self.assertEqual("unverified", self.scan(nested, operations)["status"])
