"""Check the configured Local Release path through a packaged smoke."""

from pathlib import Path
import unittest
from unittest.mock import patch

from LAYER_2_LOCAL_RELEASE_C63.LAYER_2_LOCAL_RELEASE_C63__shared import (
    LocalReleaseRun,
    run_local_release,
)
from .LAYER_2_LOCAL_RELEASE_C63__tests__shared import SimpleReleaseFixture


class DefaultReleasePlanTests(SimpleReleaseFixture, unittest.TestCase):
    def test_default_release_requires_dev_e2e_and_packaged_smoke(self):
        runner, calls = self._runner()
        path = (
            Path(__file__).parents[3]
            / "LAYER_5_QUALITY_ASSURANCE_C223/LAYER_1_TEST_GATES_C96/test_gates.toml"
        )
        with patch(
            "LAYER_1_TEST_GATES_C96.LAYER_1_TEST_GATES_C96__shared._CONFIG",
            path,
        ):
            result = run_local_release(
                self.root, run_id="default-smoke", runner=runner
            )
        self.assertEqual("completed", result["outcome"], result)
        self.assertEqual(
            ["preflight", "static", "dev-canary", "canary"],
            [
                argv[argv.index("--phase") + 1]
                for argv in calls
                if "--phase" in argv
            ],
        )

    def test_delivery_refuses_missing_or_mismatched_gate_evidence(self):
        verify = LocalReleaseRun._verify_gate_proofs
        for fault in ("missing-gate", "image-id", "project"):
            with self.subTest(fault=fault):
                runner, _ = self._runner()
                with patch.object(
                    LocalReleaseRun,
                    "_verify_gate_proofs",
                    lambda run: self._mismatch_before_delivery(
                        run, fault, verify
                    ),
                ):
                    result = run_local_release(
                        self.root, run_id=fault, runner=runner
                    )
                self.assertEqual("failed", result["outcome"], result)
                self.assertIn("gate-evidence-unverified", result["error"])
                self.assertEqual(
                    "obsolete", (self.installed / "old.txt").read_text()
                )
        self.start_container.assert_not_called()

    def _mismatch_before_delivery(self, run, fault, verify):
        proofs = run.journal.data["proofs"]
        if fault == "missing-gate":
            proofs.pop("static tests")
        else:
            inputs = proofs["verify candidate canary"]["inputs"]
            if fault == "image-id":
                inputs["artifact"][0] = "sha256:" + "f" * 64
            else:
                inputs["target"] = {**inputs["target"], "target": "0" * 64}
        verify(run)
