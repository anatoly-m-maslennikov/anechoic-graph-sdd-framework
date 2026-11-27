"""Support for full-suite tests."""

from contextlib import redirect_stderr, redirect_stdout
import io
from pathlib import Path
import subprocess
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


class SuiteExecutionSupport:
    def test_existing_optins_are_forwarded_without_inventing_image_inputs(
        self,
    ) -> None:
        module = self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_"
            "TOOLS/FEATURE_PROJECT_TOOLS__tests/test_one.py"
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
                self._assert_sibling_environment(
                    child, environment_name, command
                )

    def _assert_sibling_environment(self, child, environment_name, command):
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
                    / ("release" if child == full.CODE_ROOTS[1] else "setup")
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
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/"
            "canonical_import.py",
            "VALUE = 'canonical'\n",
        )
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/"
            "shared_name.py",
            "VALUE = 'tools'\n",
        )
        self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_"
            "TOOLS/FEATURE_PROJECT_TOOLS__tests/shared_name.py",
            "VALUE = 'tests'\n",
        )
        module = self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_"
            "TOOLS/FEATURE_PROJECT_TOOLS__tests/test_import_path.py",
            "import unittest\n"
            "from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.canonical_import "
            "import VALUE as canonical\n"
            "from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS."
            "FEATURE_PROJECT_TOOLS__tests.shared_name "
            "import VALUE as local\n"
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
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_"
            "TOOLS/FEATURE_PROJECT_TOOLS__tests/test_component_imports.py",
            "import unittest\n"
            "from MCP_PATCHBAY_C21 import FEATURE_MCP\n"
            "from IWE_CONSOLE_C43.APP_IWE_CONSOLE import "
            "FEATURE_IWE_CONSOLE_BACKEND as app_backend\n"
            "class Test(unittest.TestCase):\n"
            " def test_imports(self):\n"
            "  self.assertEqual('mcp', FEATURE_MCP.VALUE)\n"
            "  self.assertEqual('workbench', app_backend.VALUE)\n",
        )
        self.assertEqual(0, self.run_suite(), self.errors.getvalue())

    def test_module_timeout_and_command_errors_are_truthful_failures(
        self,
    ) -> None:
        module = self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_"
            "TOOLS/FEATURE_PROJECT_TOOLS__tests/test_one.py"
        )
        later = self.file(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_"
            "TOOLS/FEATURE_PROJECT_TOOLS__tests/test_two.py"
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
            self._assert_module_error(error, module, later, passing)

    def _assert_module_error(self, error, module, later, passing):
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
                {call.kwargs["timeout"] for call in command.call_args_list},
            )
            self.assertEqual(3600, full.MODULE_TIMEOUT_SECONDS)
            self.assertIn(module.name, self.errors.getvalue())
            self.assertIn(later.name, self.output.getvalue())
            self.assertIn(
                "tests run: 1; skipped: 0; failed modules: 1",
                self.output.getvalue(),
            )
            self._assert_timeout_output(error)

    def _assert_timeout_output(self, error):
        if (
            isinstance(error, subprocess.TimeoutExpired)
            and error.stdout is not None
        ):
            self.assertIn("partial output", self.output.getvalue())
            self.assertIn("partial errors", self.errors.getvalue())
            if isinstance(error.stdout, bytes):
                self.assertIn("partial output �", self.output.getvalue())
                self.assertIn("partial errors �", self.errors.getvalue())
