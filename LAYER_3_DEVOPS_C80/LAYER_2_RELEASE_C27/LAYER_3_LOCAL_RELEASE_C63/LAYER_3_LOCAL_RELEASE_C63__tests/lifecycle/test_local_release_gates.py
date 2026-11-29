"""Verify Local Release suite switches and continuation."""

import subprocess
import unittest
from importlib import import_module
from unittest.mock import patch

from LAYER_3_LOCAL_RELEASE_C63.LAYER_3_LOCAL_RELEASE_C63__shared import (
    run_local_release,
)

SimpleReleaseFixture = import_module(
    "LAYER_3_LOCAL_RELEASE_C63.LAYER_3_LOCAL_RELEASE_C63__tests."
    "LAYER_3_LOCAL_RELEASE_C63__tests__shared"
).SimpleReleaseFixture

_GATE_CONFIG = "LAYER_1_TEST_GATES_C96.LAYER_1_TEST_GATES_C96__shared._CONFIG"


class LocalReleaseGateTests(SimpleReleaseFixture, unittest.TestCase):
    def _gate_settings(self, **switches):
        config = self.root / "test_gates.toml"
        defaults = {
            "preflight": True,
            "static": True,
            "dev-canary": True,
            "functional": False,
            "unit": False,
            "console": False,
            "image-tests": True,
            "canary": True,
        }
        config.write_text(
            'functional_mode = "full"\n[suites]\n'
            + "".join(
                f"{suite} = {str(enabled).lower()}\n"
                for suite, enabled in (defaults | switches).items()
            ),
            encoding="utf-8",
        )
        return config

    def test_configured_suite_is_pinned_on_continue(self):
        runner, calls = self._runner()
        config = self._gate_settings(functional=True)

        def fail_functional(argv, cwd):
            if (
                "--phase" in argv
                and argv[argv.index("--phase") + 1] == "functional"
            ):
                return subprocess.CompletedProcess(argv, 1, "", "test failed")
            return runner(argv, cwd)

        with patch(_GATE_CONFIG, config):
            first = run_local_release(
                self.root, run_id="gate-plan", runner=fail_functional
            )
        self.assertEqual("functional_tests", first["failed_step"], first)
        with patch(_GATE_CONFIG, self.root / "missing.toml"):
            result = run_local_release(
                self.root, run_id="gate-plan", resume=True, runner=runner
            )

        self.assertEqual("completed", result["outcome"], result)
        self.assertEqual(
            [
                "preflight tests",
                "static tests",
                "dev e2e canary",
                "functional tests",
                "verify candidate image",
                "verify candidate canary",
            ],
            result["evidence"]["test_gates"],
        )
        self.assertEqual("full", result["evidence"]["functional_suite"])
        phases = [
            argv[argv.index("--phase") + 1]
            for argv in calls
            if "--phase" in argv
        ]
        self.assertEqual(
            "preflight static dev-canary functional image-tests canary".split(),
            phases,
        )

    def test_missing_switch_refuses_start_before_commands(self):
        runner, calls = self._runner()
        config = self._gate_settings()
        config.write_text(
            config.read_text(encoding="utf-8").replace(
                "\ncanary = true\n", "\n"
            ),
            encoding="utf-8",
        )
        with patch(_GATE_CONFIG, config):
            result = run_local_release(
                self.root, run_id="invalid-gate-plan", runner=runner
            )
        self.assertEqual("validate_inputs", result["failed_step"], result)
        self.assertIn("local-release-test-gates-invalid", result["error"])
        self.assertEqual([], calls)

    def test_disabled_suites_are_omitted_from_commands_and_proofs(self):
        runner, calls = self._runner()
        config = self._gate_settings(
            preflight=False,
            static=False,
            canary=False,
            unit=True,
            **{"dev-canary": False, "image-tests": False},
        )
        with patch(_GATE_CONFIG, config):
            result = run_local_release(
                self.root, run_id="unit-only", runner=runner
            )
        self.assertEqual("completed", result["outcome"], result)
        self.assertEqual(["unit tests"], result["evidence"]["test_gates"])
        self.assertEqual(
            {"unit tests"}, result["evidence"]["verified_phases"].keys()
        )
        self.assertEqual(
            ["unit"],
            [
                argv[argv.index("--phase") + 1]
                for argv in calls
                if "--phase" in argv
            ],
        )
        self.start_container.assert_called_once()

    def test_disabled_canary_keeps_image_tests_and_dev_canary_evidence(self):
        runner, _ = self._runner()
        with patch(_GATE_CONFIG, self._gate_settings(canary=False)):
            result = run_local_release(
                self.root, run_id="image-only-candidate", runner=runner
            )
        self.assertEqual("completed", result["outcome"], result)
        self.assertEqual(
            {
                "preflight tests",
                "static tests",
                "dev e2e canary",
                "verify candidate image",
            },
            result["evidence"]["verified_phases"].keys(),
        )
        self.assertIsNone(result["canary_endpoint"])
