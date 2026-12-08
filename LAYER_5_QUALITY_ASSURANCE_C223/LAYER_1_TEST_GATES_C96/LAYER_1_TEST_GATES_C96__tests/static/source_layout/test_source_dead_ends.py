"""Exercise the dead-end checker against positive and negative Python flows."""

from pathlib import Path
from textwrap import dedent
import unittest

from LAYER_1_TEST_GATES_C96.source_inventory import source_dead_ends


def rules(source):
    findings = source_dead_ends.source_findings(
        Path("sample.py"), dedent(source)
    )
    return {finding["rule"] for finding in findings}


class SourceDeadEndsTests(unittest.TestCase):
    def test_reports_unused_and_overwritten_locals_without_name_conventions(
        self,
    ):
        self.assertEqual(
            {"unused-local-value", "dead-computation"},
            rules(
                """
                def run():
                    normal = side_effect()
                    _other = 1
                    _other = 2
                    return _other
                """
            ),
        )

    def test_reports_only_statically_unreferenced_local_function_bodies(self):
        self.assertEqual(
            {"unused-local-function"},
            rules(
                """
                def run():
                    captured = 1
                    def dead():
                        return 0
                    @register
                    def callback():
                        return captured
                    return None
                """
            ),
        )

    def test_discards_resolved_constant_calls_only(self):
        self.assertEqual(
            {"dead-computation"},
            rules(
                """
                def run():
                    def constant():
                        return 4
                    constant()
                    send()
                """
            ),
        )
        self.assertFalse(
            rules(
                """
                def run():
                    def constant():
                        return 4
                    from messages import constant
                    constant()
                """
            ),
        )

    def test_local_dictionary_writes_require_no_read_or_escape(self):
        self.assertEqual(
            {"write-only-local-state"},
            rules(
                """
                def run():
                    local = {}
                    local["name"] = "example"
                """
            ),
        )
        self.assertFalse(
            rules(
                """
                def run():
                    local = {}
                    local["name"] = 1
                    local["name"] += 1
                    send(local)
                """
            ),
        )

    def test_reflection_and_captured_assignments_are_excluded(self):
        self.assertFalse(
            rules(
                """
                def reflected():
                    value = 1
                    return locals()

                def captures():
                    captured = 1
                    captured = 2
                    return lambda: captured
                """
            ),
        )

    def test_comprehension_counts_as_a_use(self):
        self.assertFalse(
            rules(
                """
                def run(items):
                    boundary = 4
                    def admit(item):
                        return item > 0
                    return [item for item in items if admit(item) and item < boundary]
                """
            ),
        )

    def test_checks_discarded_literal_builtins_and_local_helpers(self):
        source = """
            def run():
                def double(value):
                    return value * 2
                unused = double(3)
                len((1, 2))
                dependent = double(4)
                return dependent
            """
        findings = list(
            source_dead_ends.source_findings(Path("sample.py"), dedent(source))
        )
        self.assertEqual(
            ["dead-computation"] * 2, [f["rule"] for f in findings]
        )
        self.assertTrue(all(f["status"] == "confirmed" for f in findings))

    def test_keeps_raising_effectful_and_shadowed_calls_unverified(self):
        source = """
            def run(port, source, len):
                checked = port.value
                length = len((1, 2))
                failing = 1 / 0
                mismatch = min((1,), [2])
                source.send()
            """
        findings = list(
            source_dead_ends.source_findings(Path("sample.py"), dedent(source))
        )
        self.assertEqual(4, len(findings))
        self.assertTrue(all(f["status"] == "unverified" for f in findings))

    def test_module_binding_shadows_builtin(self):
        self.assertFalse(
            rules("""
            def len(value):
                return side_effect(value)
            def run():
                len((1, 2))
        """)
        )

    def test_unused_effectful_overwrite_stays_unverified(self):
        source = """
            def run():
                value = load()
                value = 0
                return value
            """
        findings = list(
            source_dead_ends.source_findings(Path("sample.py"), dedent(source))
        )
        self.assertEqual(
            [("overwritten-value", "unverified")],
            [(f["rule"], f["status"]) for f in findings],
        )
