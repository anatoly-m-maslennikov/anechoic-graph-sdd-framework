"""Tests for the configured typed-lint static-phase hook."""

import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from LAYER_1_TEST_GATES_C96 import boundary_lint
from LAYER_1_TEST_GATES_C96.gate_suite import (
    static_checks,
)


class TypedLintTests(unittest.TestCase):
    def test_grouped_modes_skip_warn_or_fail(self):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        settings = static_checks.static_check_settings
        source = static_checks.FRAMEWORK / settings._PATH
        groups = source.read_text().split("[static_checks.tests]", 1)[1]
        groups = (
            ("[static_checks.tests]" + groups)
            .replace('status = "error"', 'status = "off"')
            .replace('status = "warning"', 'status = "off"')
            .replace('prose_writing = "warning"', 'prose_writing = "off"')
            .replace('state_boundaries = "error"', 'state_boundaries = "off"')
            .replace(
                'python_dead_ends = "warning"', 'python_dead_ends = "off"'
            )
            .replace(
                'studio_resource_caps = "error"',
                'studio_resource_caps = "off"',
            )
            .replace('technical_debt = "report"', 'technical_debt = "off"')
        )
        plan = root / settings._PATH
        plan.parent.mkdir(parents=True)
        with patch.object(static_checks, "check_source_timeouts") as scanner:
            for mode, outcome, invocations in (
                ("off", 0, 0),
                ("warning", 0, 1),
                ("error", 1, 1),
                ("unknown", 2, 0),
            ):
                with self.subTest(mode=mode):
                    plan.write_text(
                        groups.replace(
                            'timeouts = "default"', f'timeouts = "{mode}"'
                        )
                    )
                    scanner.reset_mock(return_value=True)
                    scanner.return_value = 1
                    results = []
                    with settings.collect(results):
                        self.assertEqual(outcome, static_checks.check(root))
                    self.assertEqual(invocations, scanner.call_count)
                    self.assertEqual(
                        {"warning": ["yellow"], "error": ["red"]}.get(
                            mode, []
                        ),
                        [result["result"] for result in results],
                    )
            plan.write_text(
                groups.replace('timeouts = "default"', 'timeouts = "warning"')
            )
            scanner.return_value = 2
            self.assertEqual(1, static_checks.check(root))

    def test_static_checks_inherit_group_mode_with_explicit_override(self):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        settings = static_checks.static_check_settings
        source = (static_checks.FRAMEWORK / settings._PATH).read_text()
        plan = root / settings._PATH
        plan.parent.mkdir(parents=True)
        plan.write_text(
            source.replace('parameters = "default"', 'parameters = "off"')
        )
        modes = settings.load(root)
        assert modes is not None
        self.assertEqual("warning", modes["module_statements"])
        self.assertEqual("warning", modes["nesting"])
        self.assertEqual("off", modes["parameters"])
        self.assertEqual("error", modes["mypy"])
        self.assertEqual("warning", modes["python_dead_ends"])
        self.assertEqual("warning", modes["code_access"])
        self.assertEqual("warning", modes["call_boundaries"])
        self.assertEqual("warning", modes["storage_imports"])
        self.assertEqual("warning", modes["test_package_access"])
        self.assertEqual("error", modes["state_boundaries"])
        self.assertEqual("off", modes["python_write_encapsulation"])
        self.assertEqual("off", modes["python_module_encapsulation"])
        self.assertEqual("warning", modes["encapsulation_contracts"])
        self.assertEqual("warning", modes["resource_obligations"])

    def test_call_boundaries_can_run_without_import_or_state_checks(self):
        settings = static_checks.static_check_settings
        modes = settings.load(static_checks.FRAMEWORK)
        assert modes is not None
        modes.update(
            code_access="off",
            state_boundaries="off",
            import_ownership="off",
            storage_imports="off",
        )
        with patch.object(static_checks, "_run", return_value=0) as run:
            self.assertEqual(
                [0, 0],
                list(
                    static_checks._boundary_checks(
                        static_checks.FRAMEWORK, modes
                    )
                ),
            )
        command = run.call_args.args[1]
        self.assertIn("--call-severity", command)
        self.assertEqual(command[-2:], ("--storage-import-severity", "off"))
        self.assertNotIn("--import-component", command)

    def test_call_denials_follow_the_configured_severity(self):
        for severity, expected in (("warning", 0), ("error", 1)):
            with self.subTest(severity=severity):
                args = [
                    "boundary_lint",
                    str(static_checks.FRAMEWORK),
                    "--state-severity",
                    "off",
                    "--call-severity",
                    severity,
                    "--report",
                ]
                output = StringIO()
                with (
                    patch("sys.argv", args),
                    patch.object(
                        boundary_lint, "_analyze", return_value=(0, 0, 1)
                    ),
                    redirect_stdout(output),
                ):
                    self.assertEqual(expected, boundary_lint.main())
                _, report = output.getvalue().split(" ", 1)
                self.assertEqual(
                    [["call_boundaries", severity, 1]], json.loads(report)
                )

    def test_storage_alone_uses_boundary_invocation(self):
        modes = static_checks.static_check_settings.load(
            static_checks.FRAMEWORK
        )
        assert modes is not None
        modes.update(
            code_access="off",
            state_boundaries="off",
            call_boundaries="off",
            import_ownership="off",
        )
        with patch.object(static_checks, "_run", return_value=0) as run:
            list(
                static_checks._boundary_checks(static_checks.FRAMEWORK, modes)
            )
        command = run.call_args.args[1]
        self.assertEqual(
            command[-2:], ("--storage-import-severity", "warning")
        )
        run.reset_mock()
        modes["storage_imports"] = "off"
        with patch.object(static_checks, "_run", run):
            list(
                static_checks._boundary_checks(static_checks.FRAMEWORK, modes)
            )
        run.assert_not_called()

    def test_storage_request_is_optional_and_keeps_existing_shape(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        inputs = {"control_root": "control", "structure": {}, "config": {}}
        with patch.object(
            boundary_lint, "_request", side_effect=[inputs, [0, []]]
        ) as request:
            self.assertEqual(
                (0, 0, 0),
                boundary_lint._analyze(root, None, False, False, False),
            )
        self.assertNotIn("storage_import_owners", request.call_args.args[1])
        owners = {"filesystem": ["a"], "database": ["b"]}
        with patch.object(
            boundary_lint, "_request", side_effect=[inputs, [0, [], 1, 0]]
        ) as request:
            self.assertEqual(
                (0, 0, 1, 0),
                boundary_lint._analyze(root, None, False, False, True, owners),
            )
        self.assertEqual(
            owners, request.call_args.args[1]["storage_import_owners"]
        )

    def test_unavailable_structure_reports_error_for_each_enabled_boundary(
        self,
    ):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        args = [
            "boundary_lint",
            str(root),
            "--import-component",
            "C14",
            "--import-severity",
            "warning",
            "--state-severity",
            "off",
            "--call-severity",
            "warning",
            "--storage-import-severity",
            "error",
            "--report",
        ]
        output, diagnostics = StringIO(), StringIO()
        with (
            patch("sys.argv", args),
            patch.object(
                boundary_lint,
                "_analyze",
                side_effect=ValueError("No admitted Structure"),
            ),
            redirect_stdout(output),
            redirect_stderr(diagnostics),
        ):
            self.assertEqual(2, boundary_lint.main())
        self.assertIn("No admitted Structure", diagnostics.getvalue())
        _, report = output.getvalue().split(" ", 1)
        self.assertEqual(
            [
                ["code_access", "warning", 2],
                ["call_boundaries", "warning", 2],
                ["storage_imports", "error", 2],
            ],
            json.loads(report),
        )

    def test_storage_modes_and_report(self):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        for severity, expected in (("off", 0), ("warning", 0), ("error", 1)):
            args = [
                "boundary_lint",
                str(root),
                "--state-severity",
                "off",
                "--storage-import-severity",
                severity,
                "--report",
            ]
            output = StringIO()
            with (
                patch("sys.argv", args),
                patch.object(
                    boundary_lint, "_analyze", return_value=(0, 0, 0, 1)
                ) as analyze,
                redirect_stdout(output),
            ):
                self.assertEqual(expected, boundary_lint.main())
            if severity == "off":
                analyze.assert_not_called()
                self.assertEqual("", output.getvalue())
            else:
                self.assertEqual(
                    {"filesystem": [], "database": []},
                    analyze.call_args.kwargs["storage_import_owners"],
                )
                _, report = output.getvalue().split(" ", 1)
                self.assertEqual(
                    [["storage_imports", severity, 1]], json.loads(report)
                )
                results = []
                with static_checks.static_check_settings.collect(results):
                    static_checks._boundary_results(
                        output.getvalue(), "detail"
                    )
                self.assertEqual(
                    "yellow" if severity == "warning" else "red",
                    results[0]["result"],
                )
                self.assertEqual("detail", results[0]["stderr"])

    def test_storage_owners_read_only_when_requested(self):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        plan = root / static_checks.static_check_settings._PATH
        plan.parent.mkdir(parents=True)
        plan.write_text(
            '[storage_import_owners]\nfilesystem = ["src/a"]\ndatabase = ["src/b"]\n'
        )
        self.assertEqual(
            {"filesystem": ["src/a"], "database": ["src/b"]},
            boundary_lint._storage_owners(root),
        )
        plan.write_text('[storage_import_owners]\nfilesystem = "bad"\n')
        with self.assertRaises(ValueError):
            boundary_lint._storage_owners(root)

    def test_lint_reports_denied_and_silent_actions(self):
        rows = [
            (
                "",
                "src/a.py",
                "",
                "action",
                1,
                "CTX",
                "deadEnd",
                True,
                "",
                "[]",
                "",
            ),
            (
                "",
                "src/a.py",
                "",
                "action",
                2,
                "CTX",
                "hasEffects",
                False,
                "",
                '[{"line": 2, "kind": "write", "name": "CTX"}]',
                "",
            ),
            (
                "",
                "src/a.py",
                "",
                "declared",
                3,
                "CTX",
                "declaredNoOp",
                False,
                "",
                "[]",
                "",
            ),
        ]
        errors = StringIO()
        with redirect_stderr(errors):
            self.assertEqual(1, boundary_lint._report(rows))
        self.assertIn("silent state action action", errors.getvalue())
        self.assertIn("state write denied", errors.getvalue())
        self.assertNotIn("declared", errors.getvalue())

    def make_package(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        for name in static_checks.CODE_ROOTS:
            (root / name).mkdir(parents=True, exist_ok=True)
        package = root / static_checks.CODE_ROOTS[0] / "frontend"
        package.mkdir()
        manifest = package / "package.json"
        data = {
            "scripts": {"lint": "eslint ."},
            "devDependencies": {"eslint": "*", "typescript-eslint": "*"},
        }
        manifest.write_text(json.dumps(data), encoding="utf-8")
        return root, package, manifest, data

    def test_import_deferral_retains_required_state(self):
        root, _, _, _ = self.make_package()
        suite = (
            root
            / static_checks.CODE_ROOTS[0]
            / ("FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS")
        )
        suite.mkdir(parents=True)
        (suite / "test_suite__pub.py").touch()
        config = root / static_checks.ENGINE_CONFIG
        config.parent.mkdir(parents=True)
        config.write_text(
            "[tool.anechoic.test_suite]\nenforce_import_analysis = false\n"
        )

        with patch.object(static_checks, "_run", return_value=0) as run:
            self.assertEqual(list(static_checks._boundary_checks(root)), [0])
        self.assertEqual(run.call_count, 1)
        self.assertIn("--require-state", run.call_args.args[1])
        self.assertNotIn("--import-component", run.call_args.args[1])

    def test_only_configured_typed_lint_packages_gate_the_static_phase(self):
        root, package, manifest, data = self.make_package()
        self.assertEqual(list(static_checks.npm_static_commands(root)), [])
        (package / "eslint.config.js").write_text(
            "export default []\n", encoding="utf-8"
        )
        self.assertEqual(
            list(static_checks.npm_static_commands(root)), [(package, "lint")]
        )

        def execute(command, **kwargs):
            return SimpleNamespace(returncode=int(command[0] == "npm"))

        with (
            patch.object(
                static_checks.python_bytecode, "check", return_value=0
            ),
            patch.object(
                static_checks.python_launch_policy, "check", return_value=0
            ),
            patch.object(static_checks.source_sizes, "check", return_value=0),
            patch.object(
                static_checks, "check_source_timeouts", return_value=0
            ),
            patch.object(
                static_checks.source_languages, "check", return_value=0
            ),
            patch.object(
                static_checks.python_boundaries, "check", return_value=0
            ),
            patch.object(
                static_checks.subprocess, "run", side_effect=execute
            ) as run,
        ):
            self.assertEqual(static_checks.check(root), 1)
            (npm,) = (
                item for item in run.call_args_list if item.args[0][0] == "npm"
            )
            self.assertEqual(npm.args[0], ("npm", "run", "lint"))
            self.assertEqual(npm.kwargs["cwd"], package)
            data["scripts"]["check:types"] = "tsc --noEmit"
            manifest.write_text(json.dumps(data), encoding="utf-8")
            run.reset_mock()
            self.assertEqual(static_checks.check(root), 1)
            self.assertEqual(
                [("npm", "run", "check:types"), ("npm", "run", "lint")],
                [
                    item.args[0]
                    for item in run.call_args_list
                    if item.args[0][0] == "npm"
                ],
            )

    def test_language_gate_reports_baseline_and_enforces_only_when_enabled(
        self,
    ):
        gate = static_checks.source_languages
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        config = (
            root
            / "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72"
            / "engine/pyproject.toml"
        )
        config.parent.mkdir(parents=True)
        config.write_text("[tool.anechoic.test_suite]\n", encoding="utf-8")
        python = Path("model.py")
        web = Path("app.jsx")
        (root / python).write_text(
            "from dataclasses import dataclass\n@dataclass\nclass M: pass\n"
        )
        (root / web).write_text("const x = 1;\n")
        with (
            patch.object(
                gate.source_comments,
                "source_paths",
                return_value=[python, web],
            ) as paths,
            redirect_stdout(StringIO()) as output,
            redirect_stderr(StringIO()) as errors,
        ):
            self.assertEqual(gate.check(root), 0)
            self.assertIn("2 findings", output.getvalue())
            self.assertEqual(errors.getvalue(), "")
            paths.assert_called_with(root, gate.SUFFIXES, (".",))
            config.write_text(
                "[tool.anechoic.test_suite]\nenforce_source_languages = true\n"
            )
            self.assertEqual(gate.check(root), 1)
            self.assertIn("model.py:2:", errors.getvalue())
            self.assertIn("app.jsx", errors.getvalue())
            config.write_text(
                "[tool.anechoic.test_suite]\n"
                + 'enforce_source_languages = "yes"\n'
            )
            self.assertEqual(gate.check(root), 2)
            self.assertIn("must be a boolean", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
