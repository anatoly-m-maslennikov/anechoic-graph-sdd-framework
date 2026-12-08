"""Check optional exception notes with and without primary delivery."""

import ast
from textwrap import dedent
import unittest

from LAYER_1_TEST_GATES_C96.failure_paths import (
    hidden_failures__shared as gate,
)


_LOCAL_NOTE = """\
    import json

    def run(lines):
        def decode(line):
            try:
                return json.loads(line)
            except ValueError:
                return None

        try:
            perform()
        except Exception as failure:
            try:
                note = {}
                note["recent"] = [
                    item for line in lines if (item := decode(line))
                ]
                BaseException.add_note(failure, json.dumps(note))
            except BaseException:
                pass
            raise
"""

_REVIEW_NOTE = """\
    import json

    def decode(line):
        try:
            return json.loads(line)
        except ValueError:
            return None

    def enrich(failure, lines):
        note = {}
        note["recent"] = [
            item for line in lines if (item := decode(line))
        ][-8:]
        failure.add_note("recent events: " + json.dumps(note))
        return "state" in note
"""


class OptionalDiagnosticFailures(unittest.TestCase):
    def findings(self, source):
        return [
            (rule, priority)
            for _, _, rule, _, priority in gate.source_findings(
                ast.parse(dedent(source))
            )
        ]

    def test_guarded_note_preserves_original_failure(self):
        self.assertEqual([], self.findings(_LOCAL_NOTE))
        observed = []
        primary = ValueError("operation failed")

        def perform():
            raise primary

        namespace = {"perform": perform}
        exec(compile(dedent(_LOCAL_NOTE), "<fixture>", "exec"), namespace)
        for lines in (["broken", '{"phase": "startup"}'], [object()]):
            with self.assertRaises(ValueError) as raised:
                namespace["run"](lines)
            observed.append(raised.exception)
        self.assertEqual([primary, primary], observed)
        self.assertIs(primary, observed[0])
        self.assertIs(primary, observed[1])
        self.assertEqual(
            ['{"recent": [{"phase": "startup"}]}'], primary.__notes__
        )

    def test_diagnostic_result_without_primary_delivery_stays_in_review(self):
        self.assertEqual(
            [("fallback_after_exception", "review")],
            self.findings(_REVIEW_NOTE),
        )

    def test_using_the_diagnostic_value_in_an_outcome_keeps_the_warning(self):
        for use in (
            'return "recent" in note',
            "return dict(note)",
            "return note",
        ):
            with self.subTest(use=use):
                self.assertEqual(
                    [("fallback_after_exception", "warning")],
                    self.findings(
                        _REVIEW_NOTE.replace('return "state" in note', use)
                    ),
                )

    def test_other_calls_of_the_decoder_keep_the_warning(self):
        source = (
            _REVIEW_NOTE
            + "    def primary(line):\n        return decode(line)\n"
        )
        self.assertEqual(
            [("fallback_after_exception", "warning")], self.findings(source)
        )

    def test_optional_diagnostic_context_does_not_hide_other_protected_calls(
        self,
    ):
        source = _REVIEW_NOTE.replace(
            "return json.loads(line)",
            "commit()\n            return json.loads(line)",
        )
        self.assertEqual(
            [("fallback_after_exception", "warning")], self.findings(source)
        )

    def test_cleanup_exception_still_masks_build_failure(self):
        source = """
            def build():
                try:
                    perform()
                finally:
                    if cleanup():
                        raise RuntimeError("cleanup failed")
        """
        self.assertEqual(
            [("finally_masks_exception", "warning")], self.findings(source)
        )
