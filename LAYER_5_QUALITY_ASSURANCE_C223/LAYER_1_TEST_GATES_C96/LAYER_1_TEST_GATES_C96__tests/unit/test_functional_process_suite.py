"""Check the separate Studio-native functional process registry."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from LAYER_1_TEST_GATES_C96 import functional_process_suite as suite


class FunctionalProcessSuiteTests(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.binary = self.root / "anechoic-db-kernel"
        self.binary.write_text("#!/bin/sh\n", encoding="utf-8")
        self.binary.chmod(0o700)
        self.atoms = self.root / "atoms"
        self.atoms.mkdir()
        self.artifact = self.root / "native-cases.json"
        self.payload = {
            "schema": "native-startup-release-cases/v1",
            "cases": [{
                "case_id": "c201-issued-native-startup-grants",
                "command_module": "native.startup",
                "command_path": "native_startup_grants.py",
                "required_artifacts": ["c202_binary", "studio_atoms"],
                "authorities": [{"path": "active.md", "sha256": "a"}],
                "owner_roster": ["C211", "C217", "C213"],
                "bindings": [{"pin": "AN-S-5339@2", "binding_sha256": "b"}],
            }],
        }
        self.artifact.write_bytes(self._generated_bytes())
        (self.root / "native_startup_grants.py").write_text("", encoding="utf-8")

    def _generated_bytes(self):
        return (suite.json.dumps(
            self.payload, sort_keys=True, separators=(",", ":")
        ) + "\n").encode()

    def test_artifact_is_exact_and_binds_each_authority_and_sidecar_digest(self):
        with patch.object(suite, "generate", return_value=self.payload):
            manifest = suite.checked_manifest(self.root, self.artifact)
        self.assertEqual(1, len(manifest))
        case = manifest[0]
        self.assertEqual("c201-issued-native-startup-grants", case["name"])
        self.assertEqual(["c202_binary", "studio_atoms"], case["required_artifacts"])
        self.assertTrue(case["command_sha256"])
        self.assertEqual("a", case["authorities"][0]["sha256"])
        self.assertEqual("b", case["bindings"][0]["binding_sha256"])

    def test_unavailable_artifact_is_a_recorded_failure_not_a_skip(self):
        missing = self.root / "missing-kernel"
        with patch.object(suite, "generate", return_value=self.payload):
            status, rows = suite.run_registered_cases(
                self.root, missing, self.atoms, self.artifact
            )
        self.assertEqual(1, status)
        self.assertEqual(("failed", 1), (rows[0]["status"], rows[0]["exit_code"]))
        self.assertIn("required executable", rows[0]["stderr"])

    def test_generated_command_records_its_exit_and_elapsed_time(self):
        with patch.object(suite, "generate", return_value=self.payload), patch.object(
            suite.subprocess, "run"
        ) as run:
            run.return_value.returncode = 0
            run.return_value.stdout = "PASS\n"
            run.return_value.stderr = ""
            status, rows = suite.run_registered_cases(
                self.root, self.binary, self.atoms, self.artifact
            )
        self.assertEqual(0, status)
        self.assertEqual(("passed", 0), (rows[0]["status"], rows[0]["exit_code"]))
        self.assertGreaterEqual(rows[0]["elapsed_seconds"], 0)
        self.assertIn("-m", run.call_args.args[0])
        self.assertEqual(str(self.artifact), run.call_args.args[0][-1])
        self.assertNotIn("timeout", run.call_args.kwargs)


if __name__ == "__main__":
    unittest.main()
