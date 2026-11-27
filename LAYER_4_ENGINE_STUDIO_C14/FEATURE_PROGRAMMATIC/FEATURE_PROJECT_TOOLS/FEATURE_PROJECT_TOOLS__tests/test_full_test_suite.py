"""Discovery and execution of the shared full-suite entry point."""

from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
import io
from pathlib import Path
import tempfile
import unittest

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS import (
    test_suite__shared as full,
)

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.FEATURE_PROJECT_TOOLS__tests \
    ._suite_discovery_support import SuiteDiscoverySupport  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.FEATURE_PROJECT_TOOLS__tests \
    ._suite_execution_support import SuiteExecutionSupport  # fmt: skip

TOOLS = Path(__file__).resolve().parents[1]

PASSING = (
    "import unittest\nclass Test(unittest.TestCase):\n"
    " def test_one(self): self.assertTrue(True)\n"
)
PASSED_COUNT = full.RESULT_MARKER + '{"tests":1,"skipped":0}\n'


class FullTestSuiteTests(
    SuiteDiscoverySupport, SuiteExecutionSupport, unittest.TestCase
):
    def setUp(self) -> None:
        temporary = TOOLS.parent / ".anechoic_tmp/tests/full-test-suite"
        temporary.mkdir(parents=True, exist_ok=True)
        directory = tempfile.TemporaryDirectory(dir=temporary)
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        for name in full.CODE_ROOTS:
            (self.root / name).mkdir(parents=True, exist_ok=True)
        self.file(
            "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine/"
            "pyproject.toml",
            "[tool.ruff]\n",
        )
        self.output = io.StringIO()
        self.errors = io.StringIO()

    def file(self, relative: str, content: str = PASSING) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def run_suite(self) -> int:
        with redirect_stdout(self.output), redirect_stderr(self.errors):
            return full.run_full_suite(self.root)

    def test_platform_skip_is_reported_without_claiming_every_test_passed(
        self,
    ) -> None:
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_"
            "TOOLS/FEATURE_PROJECT_TOOLS__tests/test_skip.py",
            "import unittest\n"
            "@unittest.skip('platform fixture: symlinks unavailable')\n"
            "class Test(unittest.TestCase):\n def test_optional(self): pass\n",
        )
        self.assertEqual(0, self.run_suite())
        self.assertIn("skipped: 1", self.output.getvalue())
        self.assertIn(
            "platform fixture: symlinks unavailable", self.errors.getvalue()
        )

    def test_required_integration_skip_is_a_failure(self) -> None:
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_"
            "TOOLS/FEATURE_PROJECT_TOOLS__tests/test_fixture_e2e.py",
            "import unittest\n@unittest.skip('missing test environment')\n"
            "class Test(unittest.TestCase):\n def test_required(self): pass\n",
        )
        self.assertEqual(1, self.run_suite())
        self.assertIn(
            "Required integration tests skipped", self.errors.getvalue()
        )
        self.assertIn("skipped: 1; failed modules: 1", self.output.getvalue())

    def test_empty_suite_and_module_with_no_cases_are_failures(self) -> None:
        self.assertEqual(1, self.run_suite())
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_"
            "TOOLS/FEATURE_PROJECT_TOOLS__tests/test_empty.py",
            "VALUE = 1\n",
        )
        self.assertEqual(1, self.run_suite())
        self.assertIn("No test cases loaded", self.errors.getvalue())

    def test_symlink_test_module_is_not_executed_outside_source_root(
        self,
    ) -> None:
        original = self.file("outside.py")
        link = (
            self.root
            / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_"
            "TOOLS/FEATURE_PROJECT_TOOLS__tests/test_link.py"
        )
        link.parent.mkdir(parents=True)
        link.symlink_to(original)
        self.assertEqual(1, self.run_suite())
        self.assertIn("Test discovery failed", self.errors.getvalue())

    def test_missing_source_root_cannot_silently_shrink_the_full_suite(
        self,
    ) -> None:
        (self.root / "LAYER_4_ENGINE_STUDIO_C14").rmdir()
        self.assertEqual(1, self.run_suite())
        self.assertIn("Test discovery failed", self.errors.getvalue())

    def test_symlink_test_directory_cannot_silently_shrink_the_full_suite(
        self,
    ) -> None:
        outside = self.root / "outside"
        outside.mkdir()
        link = (
            self.root
            / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_"
            "TOOLS/FEATURE_PROJECT_TOOLS__tests"
        )
        link.parent.mkdir(parents=True)
        link.symlink_to(outside, target_is_directory=True)
        self.assertEqual(1, self.run_suite())
        self.assertIn("Test discovery failed", self.errors.getvalue())


if __name__ == "__main__":
    unittest.main()
