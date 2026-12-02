"""Test source-suite canary capability selection."""

from functools import partial
import json
import subprocess
from unittest.mock import patch

from LAYER_2_LOCAL_RELEASE_C63.LAYER_2_LOCAL_RELEASE_C63__shared import (
    LocalReleaseRun,
    run_local_release,
)


def current_canary_case(
    self,
):
    result, calls, probes = self._release_from_source_suite(
        "preflight,static,functional,unit,image,image-tests,canary",
        failed_phase="canary",
    )
    self.assertEqual(
        ("failed", "verify_candidate_canary"),
        (result["outcome"], result["failed_step"]),
        result,
    )
    self.assertEqual(
        ["preflight", "static", "functional", "image-tests", "canary"],
        [phase for phase, _ in calls],
    )
    self.assertEqual(2, len(probes))
    self.assertNotEqual(
        result["test_log_paths"]["image"],
        result["test_log_paths"]["canary"],
    )
    self.start_container.assert_not_called()


class SourceSuiteCases:
    def _release_from_source_suite(self, choices, failed_phase=None):
        source = self.root / "source"
        source.mkdir()
        engine = source / "LAYER_4_ENGINE_STUDIO_C14"
        options = {
            "source_root": source,
            "canary_root": self.root,
            "canary_settings_sha256": "e" * 64,
        }
        runner, _ = self._runner()
        calls, probes = [], []

        with (
            patch.object(
                LocalReleaseRun, "_test_gate_options", return_value=options
            ),
            patch(
                "LAYER_2_LOCAL_RELEASE_C63.local_release_progress."
                "COMMAND_ROOT",
                self.root,
            ),
            self._patch_host_commands(
                runner,
                help_probe=partial(
                    self._source_probe, source, engine, probes, choices
                ),
            ),
            patch(
                "LAYER_2_LOCAL_RELEASE_C63.local_release_runner.run_logged_"
                "test_process",
                side_effect=partial(
                    self._source_gate, source, calls, failed_phase
                ),
            ),
        ):
            result = run_local_release(
                self.root, run_id="source-gate-capabilities"
            )
        return result, calls, probes

    def test_legacy_source_suite_runs_combined_verification_once(self):
        result, calls, probes = self._release_from_source_suite(
            "preflight,static,functional,unit,image"
        )
        self.assertEqual("completed", result["outcome"], result)
        self.assertEqual(
            ["preflight", "static", "functional", "image"],
            [phase for phase, _ in calls],
        )
        self.assertEqual(1, len(probes))
        argv = calls[-1][1]
        self.assertEqual(
            self.image_id, argv[argv.index("--candidate-image") + 1]
        )
        self.assertEqual(
            str(self.root), argv[argv.index("--canary-project-root") + 1]
        )
        self.assertIn("--canary-package", argv)
        self.assertEqual(
            "e" * 64,
            json.loads(argv[argv.index("--canary-selection") + 1])[
                "runtime_settings_sha256"
            ],
        )
        self.assertEqual(
            "http://127.0.0.1:49152/anechoic/mcp", result["canary_endpoint"]
        )
        self.assertEqual(
            result["test_log_paths"]["image"],
            result["test_log_paths"]["canary"],
        )

    def _source_probe(self, source, engine, probes, choices, argv, **kwargs):
        self.assertEqual(source, kwargs["cwd"])
        self.assertEqual(str(engine), kwargs["env"]["PYTHONPATH"])
        self.assertEqual(str(engine / ".venv-dev/bin/python"), argv[0])
        self.assertIn("-B", argv)
        probes.append(argv)
        return subprocess.CompletedProcess(
            argv, 0, f"options:\n  --phase {{{choices}}}\n", ""
        )

    def _source_gate(
        self, source, calls, failed_phase, argv, cwd, log, **kwargs
    ):
        self.assertEqual(source, cwd)
        phase = argv[argv.index("--phase") + 1]
        calls.append((phase, argv))
        log.write(f"{phase} verification\n".encode())
        endpoint = (
            "ANECHOIC_CANARY_ENDPOINT http://127.0.0.1:49152/anechoic/mcp\n"
        )
        if phase == failed_phase:
            return subprocess.CompletedProcess(argv, 1, f"{phase} failed", "")
        return subprocess.CompletedProcess(
            argv, 0, endpoint if phase in {"image", "canary"} else "", ""
        )


current_canary_case.__name__ = (
    "test_current_source_suite_canary_failure_does_not_run_combined_"
    "verification"
)
setattr(SourceSuiteCases, current_canary_case.__name__, current_canary_case)
