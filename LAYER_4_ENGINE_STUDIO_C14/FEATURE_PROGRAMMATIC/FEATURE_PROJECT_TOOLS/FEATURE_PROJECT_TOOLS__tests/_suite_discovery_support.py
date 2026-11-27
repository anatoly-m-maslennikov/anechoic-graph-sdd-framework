"""Support for full-suite tests."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
import time
from unittest.mock import patch

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS import (
    test_suite__shared as full,
)
from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.test_suite__shared import APP

TOOLS = Path(__file__).resolve().parents[1]
PASSING = (
    "import unittest\nclass Test(unittest.TestCase):\n"
    " def test_one(self): self.assertTrue(True)\n"
)
PASSED_COUNT = full.RESULT_MARKER + '{"tests":1,"skipped":0}\n'


class SuiteDiscoverySupport:
    def test_discovery_covers_both_source_roots_and_excludes_inert_copies(
        self,
    ) -> None:
        selected = [
            self.file(
                "LAYER_4_ENGINE_STUDIO_C14/component/component__tests/test_"
                "engine.py"
            ),
            self.file("LAYER_4_ENGINE_STUDIO_C14/capability/test_service.py"),
            self.file(str(APP / "FEATURE_MCP__tests/test_mcp.py")),
            self.file(
                str(
                    full.WORKBENCH / "APP_IWE_CONSOLE__tests/test_workbench.py"
                )
            ),
            self.file(
                "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_"
                "PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_project.py"
            ),
            self.file(
                "LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RELEASE_C27__"
                "tests/test_release.py"
            ),
            self.file(
                "LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_PUBLIC_"
                "RELEASE_C64/LAYER_3_PUBLIC_RELEASE_C64__tests/test_public.py"
            ),
        ]
        for relative in (
            "LAYER_4_ENGINE_STUDIO_C14/.anechoic_tmp/test_generated.py",
            "LAYER_4_ENGINE_STUDIO_C14/component/component__tests/assets/"
            "project/tests/test_copied.py",
            "LAYER_4_ENGINE_STUDIO_C14/component/component__tests/golden/test_"
            "engine.v1.py",
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_"
            "TOOLS/__pycache__/test_cache.py",
            "other/tests/test_outside.py",
        ):
            self.file(
                relative,
                "raise AssertionError('inert fixture must not execute')\n",
            )
        self.assertEqual(
            sorted(selected), full.discover_test_modules(self.root)
        )

    def test_duplicate_names_and_sibling_imports_use_fresh_interpreters(
        self,
    ) -> None:
        for component, value in (("first", "alpha"), ("second", "beta")):
            folder = (
                f"LAYER_4_ENGINE_STUDIO_C14/{component}/{component}__tests"
            )
            self.file(f"{folder}/helper.py", f"VALUE = {value!r}\n")
            self.file(
                f"{folder}/test_same.py",
                "import unittest\nfrom helper import VALUE\n"
                "class Test(unittest.TestCase):\n"
                f" def test_value(self): self.assertEqual({value!r}, VALUE)\n",
            )
        self.assertEqual(0, self.run_suite(), self.errors.getvalue())
        self.assertIn(
            "tests run: 2; skipped: 0; failed modules: 0",
            self.output.getvalue(),
        )

    def test_backend_provider_is_importable_by_its_registry_name(self) -> None:
        self.file(
            str(
                full.WORKBENCH
                / "FEATURE_IWE_CONSOLE_BACKEND/fixture_provider.py"
            ),
            "VALUE = 42\n",
        )
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/component/component__tests/test_"
            "provider.py",
            "import unittest\nfrom fixture_provider import VALUE\n"
            "class Test(unittest.TestCase):\n"
            " def test_provider(self): self.assertEqual(42, VALUE)\n",
        )
        self.assertEqual(0, self.run_suite(), self.errors.getvalue())

    def test_test_and_import_errors_fail_but_later_modules_still_run(
        self,
    ) -> None:
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_"
            "TOOLS/FEATURE_PROJECT_TOOLS__tests/test_a_failure.py",
            PASSING.replace("assertTrue(True)", "assertTrue(False)"),
        )
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_"
            "TOOLS/FEATURE_PROJECT_TOOLS__tests/test_b_import.py",
            "from missing_fixture_dependency import VALUE\nprint(VALUE)\n",
        )
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_"
            "TOOLS/FEATURE_PROJECT_TOOLS__tests/test_c_good.py"
        )
        self.assertEqual(1, self.run_suite())
        self.assertIn("test_c_good.py", self.output.getvalue())
        self.assertIn("failed modules: 2", self.output.getvalue())
        self.assertIn("missing_fixture_dependency", self.errors.getvalue())

    def test_unused_import_fails_static_before_execution(self) -> None:
        dirty = self.file(
            "LAYER_4_ENGINE_STUDIO_C14/test_unused.py", "import os\n" + PASSING
        )
        self.file(".anechoic_legacy/old.py", "import sys\n")
        original = dirty.read_bytes()
        command = (
            sys.executable,
            "-B",
            str(TOOLS / "test_suite__pub.py"),
            "--project-root",
            str(self.root),
            "--phase",
        )
        for phase in ("static",):
            with self.subTest(phase=phase):
                result = subprocess.run(
                    (*command, phase),
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                self.assertEqual(1, result.returncode, result.stderr)
                self.assertIn("F401", result.stdout)
                self.assertNotIn("Test module START:", result.stdout)
                self.assertEqual(original, dirty.read_bytes())
        (report,) = (self.root / ".anechoic_tmp/test_reports").glob("*.json")
        failure = json.loads(report.read_text())
        self.assertEqual(
            ("static", "static_checks", "failed"),
            (failure["phase"], failure["step"], failure["status"]),
        )
        dirty.write_text(PASSING, encoding="utf-8")
        result = subprocess.run(
            (*command, "static"), capture_output=True, text=True, timeout=30
        )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertNotIn("Test module START:", result.stdout)

    def test_module_start_is_visible_before_the_real_module_finishes(
        self,
    ) -> None:
        ready, release = self.root / "child-ready", self.root / "release-child"
        module = self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_"
            "TOOLS/FEATURE_PROJECT_TOOLS__tests/test_waiting.py",
            "import time, unittest\nfrom pathlib import Path\n"
            "class Test(unittest.TestCase):\n def test_wait(self):\n"
            f"  Path({str(ready)!r}).touch()\n"
            "  deadline = time.monotonic() + 5\n"
            f"  while not Path({str(release)!r}).exists() "
            "and time.monotonic() < deadline:\n"
            "   time.sleep(0.01)\n"
            f"  self.assertTrue(Path({str(release)!r}).exists())\n",
        )
        with (
            patch.object(full, "_run_static_checks", return_value=0),
            ThreadPoolExecutor(max_workers=1) as driver,
        ):
            future = driver.submit(self.run_suite)
            try:
                deadline = time.monotonic() + 5
                while (
                    not ready.exists()
                    and not future.done()
                    and time.monotonic() < deadline
                ):
                    time.sleep(0.01)
                self.assertTrue(ready.exists(), self.errors.getvalue())
                self.assertFalse(future.done())
                self.assertIn(
                    f"Test module START: {module.relative_to(self.root)}",
                    self.output.getvalue(),
                )
                self.assertNotIn("Test module FINISH:", self.output.getvalue())
            finally:
                release.touch()
            self.assertEqual(
                0, future.result(timeout=5), self.errors.getvalue()
            )
        self.assertIn(
            f"Test module FINISH: {module.relative_to(self.root)}",
            self.output.getvalue(),
        )
