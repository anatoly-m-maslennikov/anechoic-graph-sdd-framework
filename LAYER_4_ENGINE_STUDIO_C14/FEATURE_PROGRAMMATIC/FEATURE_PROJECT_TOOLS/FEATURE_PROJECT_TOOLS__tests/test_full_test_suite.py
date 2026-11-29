"""Fixture-only discovery and execution of the shared full-suite entry point."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS import (
    test_suite__shared as full,
)
from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.test_suite__shared import APP

TOOLS = Path(__file__).resolve().parents[1]

PASSING = "import unittest\nclass Test(unittest.TestCase):\n def test_one(self): self.assertTrue(True)\n"
PASSED_COUNT = full.RESULT_MARKER + '{"tests":1,"skipped":0}\n'


class FullTestSuiteTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = TOOLS.parent / ".anechoic_tmp/tests/full-test-suite"
        temporary.mkdir(parents=True, exist_ok=True)
        directory = tempfile.TemporaryDirectory(dir=temporary)
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        for name in full.CODE_ROOTS:
            (self.root / name).mkdir(parents=True, exist_ok=True)
        self.file(
            "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine/pyproject.toml",
            '[tool.ruff.lint]\nselect = ["E4", "E7", "E9", "F", "C901"]\n',
        )
        self.output = io.StringIO()
        self.errors = io.StringIO()

    def file(self, relative: str, content: str = PASSING) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix == ".py":
            config = self.root / full.static_checks.ENGINE_CONFIG
            content = subprocess.run(
                (
                    sys.executable,
                    "-B",
                    "-m",
                    "ruff",
                    "format",
                    "--config",
                    str(config),
                    "-",
                ),
                input=content,
                capture_output=True,
                text=True,
                check=True,
            ).stdout
        path.write_text(content, encoding="utf-8")
        return path

    def run_suite(self) -> int:
        with redirect_stdout(self.output), redirect_stderr(self.errors):
            return full.run_full_suite(self.root)

    def test_discovery_covers_both_source_roots_and_excludes_inert_copies(
        self,
    ) -> None:
        selected = [
            self.file(
                "LAYER_4_ENGINE_STUDIO_C14/component/component__tests/test_engine.py"
            ),
            self.file("LAYER_4_ENGINE_STUDIO_C14/capability/test_service.py"),
            self.file(str(APP / "FEATURE_MCP__tests/test_mcp.py")),
            self.file(
                str(
                    full.WORKBENCH / "APP_IWE_CONSOLE__tests/test_workbench.py"
                )
            ),
            self.file(
                "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_project.py"
            ),
            self.file(
                "LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RELEASE_C27__tests/test_release.py"
            ),
            self.file(
                "LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_PUBLIC_RELEASE_C64/LAYER_3_PUBLIC_RELEASE_C64__tests/test_public.py"
            ),
        ]
        for relative in (
            "LAYER_4_ENGINE_STUDIO_C14/.anechoic_tmp/test_generated.py",
            "LAYER_4_ENGINE_STUDIO_C14/component/component__tests/assets/project/tests/test_copied.py",
            "LAYER_4_ENGINE_STUDIO_C14/component/component__tests/golden/test_engine.v1.py",
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/__pycache__/test_cache.py",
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
                f"class Test(unittest.TestCase):\n def test_value(self): self.assertEqual({value!r}, VALUE)\n",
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
            "LAYER_4_ENGINE_STUDIO_C14/component/component__tests/test_provider.py",
            "import unittest\nfrom fixture_provider import VALUE\n"
            "class Test(unittest.TestCase):\n def test_provider(self): self.assertEqual(42, VALUE)\n",
        )
        self.assertEqual(0, self.run_suite(), self.errors.getvalue())

    def test_test_and_import_errors_fail_but_later_modules_still_run(
        self,
    ) -> None:
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_a_failure.py",
            PASSING.replace("assertTrue(True)", "assertTrue(False)"),
        )
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_b_import.py",
            "from missing_fixture_dependency import VALUE\nprint(VALUE)\n",
        )
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_c_good.py"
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
        self.file(dirty.relative_to(self.root).as_posix())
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
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_waiting.py",
            "import time, unittest\nfrom pathlib import Path\n"
            "class Test(unittest.TestCase):\n def test_wait(self):\n"
            f"  Path({str(ready)!r}).touch()\n"
            "  deadline = time.monotonic() + 5\n"
            f"  while not Path({str(release)!r}).exists() and time.monotonic() < deadline:\n"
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

    def test_platform_skip_is_reported_without_claiming_every_test_passed(
        self,
    ) -> None:
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_skip.py",
            "import unittest\n@unittest.skip('platform fixture: symlinks unavailable')\n"
            "class Test(unittest.TestCase):\n def test_optional(self): pass\n",
        )
        self.assertEqual(0, self.run_suite())
        self.assertIn("skipped: 1", self.output.getvalue())
        self.assertIn(
            "platform fixture: symlinks unavailable", self.errors.getvalue()
        )

    def test_required_integration_skip_is_a_failure(self) -> None:
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_fixture_e2e.py",
            "import unittest\n@unittest.skip('missing test environment')\n"
            "class Test(unittest.TestCase):\n def test_required(self): pass\n",
        )
        self.assertEqual(1, self.run_suite())
        self.assertIn(
            "Required integration tests skipped", self.errors.getvalue()
        )
        self.assertIn("skipped: 1; failed modules: 1", self.output.getvalue())

    def test_existing_optins_are_forwarded_without_inventing_image_inputs(
        self,
    ) -> None:
        module = self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_one.py"
        )
        result = subprocess.CompletedProcess([], 0, PASSED_COUNT, "")
        with (
            patch.dict(
                full.os.environ,
                {
                    "ANECHOIC_DOCKER_QUERY_IMAGE": "actual-image",
                    "PYTHONPATH": "existing-pythonpath",
                },
            ),
            patch.object(
                full.subprocess, "run", return_value=result
            ) as command,
        ):
            with redirect_stdout(self.output), redirect_stderr(self.errors):
                observed = full.run_module(self.root, module)
            self.assertEqual((True, 1, 0), observed[:3])
            self.assertEqual((PASSED_COUNT, ""), observed[3:5])
            self.assertGreaterEqual(observed[5], 0)
            self.assertIsNone(observed[6])
            environment = command.call_args.kwargs["env"]
            self.assertNotIn("start_new_session", command.call_args.kwargs)
            self.assertNotIn("process_group", command.call_args.kwargs)
            self.assertEqual("1", environment["ANECHOIC_DOCKER_E2E"])
            self.assertEqual("1", environment["ANECHOIC_DOCKER_QUERY_E2E"])
            self.assertEqual(
                "actual-image", environment["ANECHOIC_DOCKER_QUERY_IMAGE"]
            )
            self.assertEqual(
                str(self.root / full.CODE_ROOTS[0]), environment["PYTHONPATH"]
            )

    def test_sibling_modules_use_their_own_locked_environment(self) -> None:
        result = subprocess.CompletedProcess([], 0, PASSED_COUNT, "")
        for child, environment_name in (
            (full.CODE_ROOTS[1], ".venv-release"),
            (full.CODE_ROOTS[2], ".venv-setup"),
        ):
            with self.subTest(child=child):
                module = self.file(f"{child}/package/test_example.py")
                with patch.object(
                    full.subprocess, "run", return_value=result
                ) as command:
                    self.assertTrue(
                        full.run_module(
                            self.root,
                            module,
                            {
                                "PYTHONPATH": "inherited",
                                "VIRTUAL_ENV": "/wrong/env",
                            },
                        )[0]
                    )
                args = command.call_args.args[0]
                env = command.call_args.kwargs["env"]
                self.assertEqual(
                    (
                        "uv",
                        "run",
                        "--project",
                        str(
                            self.root
                            / "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72"
                            / (
                                "release"
                                if child == full.CODE_ROOTS[1]
                                else "setup"
                            )
                        ),
                        "--locked",
                        "--no-env-file",
                        "--python",
                        "3.14",
                        "--managed-python",
                        "python",
                    ),
                    args[:10],
                )
                self.assertEqual("package.test_example", args[-1])
                self.assertEqual(str(self.root / child), env["PYTHONPATH"])
                self.assertEqual(
                    str(self.root / child / environment_name),
                    env["UV_PROJECT_ENVIRONMENT"],
                )
                self.assertNotIn("VIRTUAL_ENV", env)

    def test_child_imports_canonical_tools_and_test_package(self) -> None:
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/canonical_import.py",
            "VALUE = 'canonical'\n",
        )
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/shared_name.py",
            "VALUE = 'tools'\n",
        )
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/shared_name.py",
            "VALUE = 'tests'\n",
        )
        module = self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_import_path.py",
            "import unittest\n"
            "from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.canonical_import import VALUE as canonical\n"
            "from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.FEATURE_PROJECT_TOOLS__tests.shared_name import VALUE as local\n"
            "class ImportPathTest(unittest.TestCase):\n"
            " def test_paths(self):\n"
            "  self.assertEqual('canonical', canonical)\n"
            "  self.assertEqual('tests', local)\n",
        )
        self.assertEqual(0, self.run_suite(), self.errors.getvalue())
        self.assertIn(
            f"Test module FINISH: {module.relative_to(self.root)}",
            self.output.getvalue(),
        )

    def test_child_imports_moved_component_packages(self) -> None:
        self.file(str(APP / "__init__.py"), "VALUE = 'mcp'\n")
        self.file(
            str(full.WORKBENCH / "FEATURE_IWE_CONSOLE_BACKEND/__init__.py"),
            "VALUE = 'workbench'\n",
        )
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_component_imports.py",
            "import unittest\n"
            "from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21 import FEATURE_MCP\n"
            "from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE import FEATURE_IWE_CONSOLE_BACKEND as app_backend\n"
            "class Test(unittest.TestCase):\n"
            " def test_imports(self):\n"
            "  self.assertEqual('mcp', FEATURE_MCP.VALUE)\n"
            "  self.assertEqual('workbench', app_backend.VALUE)\n",
        )
        self.assertEqual(0, self.run_suite(), self.errors.getvalue())

    def test_empty_suite_and_module_with_no_cases_are_failures(self) -> None:
        self.assertEqual(1, self.run_suite())
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_empty.py",
            "VALUE = 1\n",
        )
        self.assertEqual(1, self.run_suite())
        self.assertIn("No test cases loaded", self.errors.getvalue())

    def test_module_timeout_and_command_errors_are_truthful_failures(
        self,
    ) -> None:
        module = self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_one.py"
        )
        later = self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_two.py"
        )
        passing = subprocess.CompletedProcess([], 0, PASSED_COUNT, "")
        for error in (
            OSError("fixture command unavailable"),
            subprocess.TimeoutExpired("fixture", 3600),
            subprocess.TimeoutExpired(
                "fixture",
                3600,
                output=b"partial output \xff\n",
                stderr=b"partial errors \xfe\n",
            ),
            subprocess.TimeoutExpired(
                "fixture",
                3600,
                output="partial output\n",
                stderr="partial errors\n",
            ),
        ):
            self.output, self.errors = io.StringIO(), io.StringIO()

            def execute(argv, **_options):
                if argv[-1].endswith(".test_one"):
                    raise error
                return passing

            with (
                self.subTest(error=error),
                patch.object(full, "_run_static_checks", return_value=0),
                patch.object(
                    full.subprocess, "run", side_effect=execute
                ) as command,
            ):
                self.assertEqual(1, self.run_suite())
                self.assertEqual(2, command.call_count)
                self.assertEqual(
                    {3600},
                    {
                        call.kwargs["timeout"]
                        for call in command.call_args_list
                    },
                )
                self.assertEqual(3600, full.MODULE_TIMEOUT_SECONDS)
                self.assertIn(module.name, self.errors.getvalue())
                self.assertIn(later.name, self.output.getvalue())
                self.assertIn(
                    "tests run: 1; skipped: 0; failed modules: 1",
                    self.output.getvalue(),
                )
                if (
                    isinstance(error, subprocess.TimeoutExpired)
                    and error.stdout is not None
                ):
                    self.assertIn("partial output", self.output.getvalue())
                    self.assertIn("partial errors", self.errors.getvalue())
                    if isinstance(error.stdout, bytes):
                        self.assertIn(
                            "partial output �", self.output.getvalue()
                        )
                        self.assertIn(
                            "partial errors �", self.errors.getvalue()
                        )

    def test_symlink_test_module_is_not_executed_outside_source_root(
        self,
    ) -> None:
        original = self.file("outside.py")
        link = (
            self.root
            / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_link.py"
        )
        link.parent.mkdir(parents=True)
        link.symlink_to(original)
        self.assertEqual(1, self.run_suite())
        self.assertIn("Test discovery failed", self.errors.getvalue())

    def test_missing_source_root_cannot_silently_shrink_the_full_suite(
        self,
    ) -> None:
        (self.root / "LAYER_4_ENGINE_STUDIO_C14").rmdir()
        with patch.object(full, "_run_static_checks", return_value=0):
            self.assertEqual(1, self.run_suite())
        self.assertIn("Test discovery failed", self.errors.getvalue())

    def test_symlink_test_directory_cannot_silently_shrink_the_full_suite(
        self,
    ) -> None:
        outside = self.root / "outside"
        outside.mkdir()
        link = (
            self.root
            / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests"
        )
        link.parent.mkdir(parents=True)
        link.symlink_to(outside, target_is_directory=True)
        self.assertEqual(1, self.run_suite())
        self.assertIn("Test discovery failed", self.errors.getvalue())


if __name__ == "__main__":
    unittest.main()
