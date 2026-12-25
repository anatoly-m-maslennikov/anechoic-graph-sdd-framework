"""Verify opt-in Studio source selection at the Static entry point."""

import json
import os
import subprocess
import unittest
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from LAYER_1_TEST_GATES_C96 import functional_suite, gate_suite, static_checks
from LAYER_1_TEST_GATES_C96.source_inventory import source_timeouts
from LAYER_1_TEST_GATES_C96.suite_runner import suite_coverage

_STUDIO = "LAYER_4_ENGINE_STUDIO_C14"
_PROGRAMMATIC = f"{_STUDIO}/FEATURE_PROGRAMMATIC"
_STUDIO_ROOTS = ("ENGINE_STUDIO_C200",)
_DEFAULT_ROOTS = (
    _STUDIO,
    "LAYER_6_RELEASE_C27",
    "LAYER_7_USER_SETUP_C65",
    "LAYER_5_QUALITY_ASSURANCE_C223",
    "ENGINE_STUDIO_C200",
)
_STUDIO_PACKAGES = tuple(f"{name}/web" for name in _STUDIO_ROOTS)
_DEFAULT_PACKAGES = (
    *_STUDIO_PACKAGES,
    f"{_PROGRAMMATIC}/IWE_CONSOLE_C43/APP_IWE_CONSOLE/"
    "FEATURE_IWE_CONSOLE_FRONTEND",
    "LAYER_6_RELEASE_C27/other-product",
)
_MODES = {
    "ruff_lint": "warning",
    "ruff_format": "error",
    "web_types": "warning",
    "web_lint": "error",
    "mypy": "warning",
}


class StaticSourceScopeTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        config = self.root / static_checks.ENGINE_CONFIG
        config.parent.mkdir(parents=True)
        config.write_text("[tool.ruff]\n[tool.mypy]\n", encoding="utf-8")
        manifest = json.dumps(
            {
                "scripts": {"check:types": "tsc --noEmit", "lint": "eslint ."},
                "devDependencies": {"eslint": "*", "typescript-eslint": "*"},
                "eslintConfig": {},
            }
        )
        for name in _DEFAULT_PACKAGES:
            package = self.root / name
            package.mkdir(parents=True)
            (package / "package.json").write_text(manifest, encoding="utf-8")

    def test_default_keeps_current_and_other_product_packages(self):
        self._assert_scope({}, _DEFAULT_ROOTS, _DEFAULT_PACKAGES)

    def test_beta_limits_scoped_checks_to_beta_and_shared_roots(self):
        self._assert_scope({"studio_only": True}, _STUDIO_ROOTS, _STUDIO_PACKAGES)

    def test_studio_boundary_inputs_do_not_fall_back_to_c14(self):
        modes = {
            "code_access": "error",
            "state_boundaries": "error",
            "storage_imports": "error",
            "call_boundaries": "warning",
        }
        with patch.dict(os.environ, {"STUDIO_BOUNDARY_MODEL": "/t/model.json"}):
            studio = static_checks._boundary_scope(modes, studio_only=True)
            legacy = static_checks._boundary_scope(modes)
        self.assertIn("C200", studio)
        self.assertNotIn("C14", studio)
        self.assertIn("--studio-boundary-model", studio)
        self.assertIn("/t/model.json", studio)
        self.assertIn("C14", legacy)
        self.assertNotIn("--studio-boundary-model", legacy)
        with self.assertRaisesRegex(ValueError, "error severity"):
            static_checks._boundary_scope(
                modes | {"code_access": "off"}, studio_only=True
            )

    def test_beta_cli_keeps_static_failure_and_rejects_partial_selection(self):
        parser = gate_suite._suite_parser(None)
        cases = (
            (["--phase", "static"], True),
            (["--phase", "static", "--test-module", "case.py"], False),
            (["--phase", "functional"], False),
        )
        for flags, allowed in cases:
            with self.subTest(flags=flags):
                args = parser.parse_args(["--studio-source-scope", *flags])
                report = {}
                with (
                    patch.object(
                        gate_suite, "_run_static_checks", return_value=1
                    ) as static,
                    redirect_stderr(StringIO()),
                ):
                    self.assertEqual(
                        1,
                        gate_suite.run_phase(
                            self.root, args, report, gate_suite.run_full_suite
                        ),
                    )
                if allowed:
                    static.assert_called_once_with(self.root, studio_only=True)
                    self.assertEqual("studio", report["static_source_scope"])
                else:
                    static.assert_not_called()
                    self.assertEqual("selection", report["step"])

    def test_beta_source_checks_do_not_use_current_web_parsers(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        beta = self.root / _STUDIO_ROOTS[0] / "example.py"
        beta.write_text("def listen():\n    return 1\n", encoding="utf-8")
        web = self.root / _DEFAULT_PACKAGES[-2] / "Current.svelte"
        web.write_text("<p>Current only</p>\n", encoding="utf-8")
        comments = static_checks.source_comments
        sizes = static_checks.source_sizes
        languages = static_checks.source_languages
        with (
            patch.object(
                comments, "web_edits", wraps=comments.web_edits
            ) as comment_parser,
            patch.object(sizes, "web_sizes") as size_parser,
            patch.object(
                languages.source_web_languages, "svelte_language_findings"
            ) as language_parser,
        ):
            comments.check_sources(self.root, roots=_STUDIO_ROOTS)
            self.assertEqual(
                [beta.relative_to(self.root).as_posix()],
                [
                    name
                    for name, _ in sizes._measurements(
                        self.root, roots=_STUDIO_ROOTS
                    )
                ],
            )
            languages.source_language_findings(self.root, roots=_STUDIO_ROOTS)
        comment_parser.assert_called_once_with(self.root, [])
        size_parser.assert_not_called()
        language_parser.assert_not_called()

    def test_host_suite_coverage_audits_host_tests_not_disabled_studio_suites(
        self,
    ):
        host_test = self.root / "Example/Example__tests/static/test_host.py"
        studio_tests = [
            self.root / name / "test_studio.py"
            for name in (_STUDIO, _STUDIO_ROOTS[0])
        ]
        uncovered = (
            self.root / "Example/Example__tests/image/test_uncovered.py"
        )
        select = functional_suite.select_phase_modules
        with (
            patch.object(
                functional_suite, "_required_unit_modules", return_value=[]
            ),
            patch.object(suite_coverage, "discover_test_modules") as discover,
        ):
            discover.return_value = [host_test, *studio_tests]
            self.assertEqual(
                [], list(suite_coverage._python_findings(self.root, select))
            )
            discover.return_value.append(uncovered)
            self.assertEqual(
                [
                    f"{uncovered.relative_to(self.root)}: test is outside every suite"
                ],
                list(suite_coverage._python_findings(self.root, select)),
            )
        with self.assertRaisesRegex(ValueError, "disabled"):
            select(self.root, studio_tests, "image", None, False)

    def test_beta_timeout_scan_excludes_other_product_but_checks_beta(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        source = "import subprocess\nsubprocess.run(['true'], timeout=7)\n"
        current = self.root / _DEFAULT_PACKAGES[-2] / "current.py"
        current.write_text(source, encoding="utf-8")
        self.assertEqual(
            [], source_timeouts.findings(self.root, roots=_STUDIO_ROOTS)
        )
        self.assertTrue(source_timeouts.findings(self.root))
        beta = self.root / _STUDIO_ROOTS[0] / "runtime.py"
        beta.write_text(source, encoding="utf-8")
        selected = source_timeouts.findings(self.root, roots=_STUDIO_ROOTS)
        self.assertEqual(1, len(selected))
        self.assertIn(beta.relative_to(self.root).as_posix(), selected[0])

    def _assert_scope(self, options, roots, packages):
        settings = static_checks.static_check_settings
        results = []
        with ExitStack() as context:
            context.enter_context(
                patch.object(settings, "load", return_value=_MODES)
            )
            run = context.enter_context(
                patch.object(static_checks, "_run", return_value=1)
            )
            unscoped = [
                context.enter_context(
                    patch.object(static_checks, name, return_value=())
                )
                for name in (
                    "_suite_checks",
                    "_boundary_checks",
                    "_source_checks",
                )
            ]
            context.enter_context(settings.collect(results))
            output = context.enter_context(redirect_stdout(StringIO()))
            context.enter_context(redirect_stderr(StringIO()))
            self.assertEqual(1, static_checks.check(self.root, **options))

        unscoped[0].assert_called_once_with(self.root, _MODES)
        unscoped[1].assert_called_once_with(
            self.root, _MODES, studio_only=bool(options)
        )
        unscoped[2].assert_called_once_with(
            self.root, _MODES, **({"code_roots": roots} if options else {})
        )
        self.assertEqual(
            bool(options), "Import ownership covers Studio" in output.getvalue()
        )
        self._assert_commands(
            [call.args for call in run.call_args_list], roots, packages
        )
        self.assertEqual(
            {
                name: (mode, "yellow" if mode == "warning" else "red")
                for name, mode in _MODES.items()
            },
            {row["path"]: (row["severity"], row["result"]) for row in results},
        )

    def _assert_commands(self, calls, roots, packages):
        commands = {label: command for label, command, _, _ in calls}
        config = static_checks.ENGINE_CONFIG
        self.assertEqual(
            (
                "check",
                "--config",
                config,
                "--extend-select",
                "F401,B006",
                "--no-fix",
                *roots,
            ),
            commands["Ruff lint"][4:],
        )
        self.assertEqual(
            ("format", "--check", "--config", config, *roots),
            commands["Ruff format"][4:],
        )
        self.assertEqual(
            ("-B", "-m", "mypy", "--config-file", config), commands["Mypy"][1:]
        )
        self.assertCountEqual(
            [
                (cwd.relative_to(self.root).as_posix(), command[-1])
                for _, command, cwd, _ in calls
                if command[0] == "npm"
            ],
            [
                (name, script)
                for name in packages
                for script in ("check:types", "lint")
            ],
        )


if __name__ == "__main__":
    unittest.main()
