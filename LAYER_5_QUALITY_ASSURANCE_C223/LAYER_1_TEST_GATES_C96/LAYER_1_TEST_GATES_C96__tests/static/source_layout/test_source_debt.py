"""Test the dependency-free, report-only Python debt measurement."""

import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from LAYER_1_TEST_GATES_C96 import static_check_settings
from LAYER_1_TEST_GATES_C96.source_inventory import source_debt, source_sizes


class SourceDebtTests(unittest.TestCase):
    def test_elif_is_flat_but_nested_flow_costs_more(self):
        source = (
            "def run(items, ready, done):\n"
            "    if ready and done:\n"
            "        for item in items:\n"
            "            print(item)\n"
            "    elif ready:\n"
            "        return None\n"
        )
        measured = source_debt.measure_python(Path("sample.py"), source)
        self.assertEqual(5, measured.cognitive)
        self.assertEqual(2, measured.nesting)
        self.assertEqual(4, measured.max_cyclomatic)

    def test_entropy_ignores_comments_and_literal_values(self):
        first = source_debt.measure_python(
            Path("sample.py"), "x = 'short'\ny = 123\n"
        )
        second = source_debt.measure_python(
            Path("sample.py"), "# comment\nx = 'different'\ny = 99\n"
        )
        self.assertEqual(2, first.entropy)
        self.assertEqual(first.entropy, second.entropy)
        self.assertGreater(second.mi, first.mi)

    def test_all_five_dimensions_contribute_to_grade(self):
        report = source_debt.summarize(
            [source_debt.FileDebt(50, 100, 7, 20, 5.5)]
        )
        self.assertEqual((50, 50, 57, 50, 50), report.breakdown)
        self.assertEqual(50.71, report.score)
        self.assertEqual("D", report.grade)
        self.assertEqual(1, report.files_with_debt)
        self.assertEqual(100, report.total_cognitive)

    def test_report_records_partial_coverage_without_failing_static(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            good = Path("good.py")
            bad = Path("bad.py")
            (root / good).write_text("number = 42\n", encoding="utf-8")
            (root / bad).write_text("def broken(\n", encoding="utf-8")
            with patch.object(
                source_debt.sources, "python_paths", return_value=[good, bad]
            ):
                rows = []
                modes = dict.fromkeys(source_sizes.LIMITS, "off") | {
                    "technical_debt": "report"
                }
                with (
                    static_check_settings.collect(rows),
                    redirect_stdout(StringIO()) as output,
                    redirect_stderr(StringIO()) as errors,
                ):
                    status = source_sizes.check(
                        root, modes, record=static_check_settings.record
                    )
            self.assertEqual(0, status)
            self.assertIn("[partial]", output.getvalue())
            self.assertIn("bad.py", errors.getvalue())
            self.assertEqual("report", rows[0]["severity"])
            self.assertEqual("partial", rows[0]["metrics"]["status"])
            self.assertEqual(1, rows[0]["metrics"]["files_analyzed"])
            self.assertEqual(1, rows[0]["metrics"]["skipped_files"])
            self.assertEqual(5, len(rows[0]["metrics"]["breakdown"]))

    def test_unavailable_report_has_no_score(self):
        rows = []
        with (
            static_check_settings.collect(rows),
            redirect_stdout(StringIO()),
            redirect_stderr(StringIO()),
            patch.object(
                source_debt.sources,
                "python_paths",
                side_effect=ValueError("inventory error"),
            ),
        ):
            source_debt.check(Path(), record=static_check_settings.record)
        self.assertEqual(0, rows[0]["exit_code"])
        self.assertEqual("unavailable", rows[0]["metrics"]["status"])
        self.assertIsNone(rows[0]["metrics"]["score"])

    def test_report_mode_does_not_inherit_error(self):
        group = "size_and_complexity"
        self.assertEqual(
            "off",
            static_check_settings._check_mode(
                group, "technical_debt", "off", "error"
            ),
        )
        self.assertEqual(
            "report",
            static_check_settings._check_mode(
                group, "technical_debt", "report", "error"
            ),
        )
        with self.assertRaisesRegex(ValueError, "expected off or report"):
            static_check_settings._check_mode(
                group, "technical_debt", "default", "error"
            )


if __name__ == "__main__":
    unittest.main()
