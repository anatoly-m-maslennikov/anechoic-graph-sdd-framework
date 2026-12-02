"""The concrete Local release flow with mocked Docker and installation."""

from __future__ import annotations

import stat
import unittest


from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    LocalReleaseError,
)
from LAYER_2_LOCAL_RELEASE_C63.LAYER_2_LOCAL_RELEASE_C63__shared import (
    run_local_release,
)  # noqa: E402


from LAYER_2_LOCAL_RELEASE_C63.LAYER_2_LOCAL_RELEASE_C63__tests import (
    LAYER_2_LOCAL_RELEASE_C63__tests__shared as fixtures,
)


from LAYER_2_LOCAL_RELEASE_C63.LAYER_2_LOCAL_RELEASE_C63__tests import (
    _release_gate_scenarios_2,
    _release_receipt_scenarios_2,
)


class SimpleLocalReleaseTests(
    _release_gate_scenarios_2.GateScenarios,
    _release_receipt_scenarios_2.ReceiptScenarios,
    fixtures.SimpleReleaseFixture,
    unittest.TestCase,
):
    def test_unsafe_product_descendant_refuses_before_any_clear(self):
        (self.product / "linked.txt").symlink_to(self.installed / "old.txt")
        self._assert_input_refused("unsafe-product")

    def test_invalid_version_refuses_before_tests_or_replacement(self):
        version = self.root / "version.toml"
        version.write_text('[framework]\nversion = "invalid"\n')
        self._assert_input_refused("invalid-version", "bump_candidate_version")
        self.assertIn('version = "invalid"', version.read_text())

    def test_release_preserves_launcher_runtime_config_and_methodology_archive(
        self,
    ):
        launcher = self.runtime / "start_mcp.py"
        launcher.write_bytes(b"existing launcher\n")
        state = self.runtime / "project_mcp_state.json"
        state.write_text("retain this runtime state\n", encoding="utf-8")
        archive = (
            self.installed / "SUPERLAYER_1_METHODOLOGY_SOURCES/retained.md"
        )
        archive.parent.mkdir()
        archive.write_text(
            "retain this methodology source\n", encoding="utf-8"
        )
        runner, _ = self._runner()
        result = run_local_release(
            self.root, run_id="launcher-state", runner=runner
        )
        self.assertEqual("completed", result["outcome"], result)
        self.assertEqual(
            self.engine_bootstrap.read_bytes(), launcher.read_bytes()
        )
        self.assertEqual(0o755, stat.S_IMODE(launcher.stat().st_mode))
        self.assertEqual(
            "keep = true\n", (self.runtime / "config.toml").read_text()
        )
        self.assertEqual("retain this runtime state\n", state.read_text())
        self.assertEqual(
            "retain this methodology source\n", archive.read_text()
        )
        self.start_container.assert_called_once()

    def test_four_component_local_version_increments_without_rollover(self):
        (self.root / "version.toml").write_text(
            '[framework]\nversion = "0.4.1.9"\n', encoding="utf-8"
        )
        runner, _ = self._runner()
        result = run_local_release(self.root, run_id="version", runner=runner)
        self.assertEqual("completed", result["outcome"])
        self.assertIn(
            'version = "0.4.1.10"', (self.root / "version.toml").read_text()
        )

    def test_workbench_node_dependencies_are_not_packaged(self):
        frontend = (
            self.root
            / "LAYER_4_ENGINE_STUDIO_C14/IWE_CONSOLE_C43/APP_IWE_CONSOLE/"
            "FEATURE_IWE_CONSOLE_FRONTEND"
        )
        dependencies = frontend / "node_modules/.bin"
        dependencies.mkdir(parents=True)
        (frontend / "package.json").write_text('{"name":"workbench"}')
        (dependencies / "vite").symlink_to("../vite/bin/vite.js")
        runner, _ = self._runner()
        result = run_local_release(
            self.root, run_id="frontend-dependencies", runner=runner
        )
        self.assertEqual("completed", result["outcome"])
        packaged = (
            self.runtime
            / "simple_local_release/package"
            / frontend.relative_to(self.root)
        )
        self.assertTrue((packaged / "package.json").is_file())
        self.assertFalse((packaged / "node_modules").exists())

    def test_preserved_ds_store_directories_do_not_block_replacement(self):
        kept, removed = (
            path.relative_to(self.control) for path in self.native_sources
        )
        self.native_sources[1].unlink()
        retained = (
            self.root / kept.parts[0],
            self.root / kept.parent,
            self.installed / "obsolete",
            self.runtime
            / "simple_local_release/package/LAYER_4_ENGINE_STUDIO_C14",
        )
        for directory in retained:
            directory.mkdir(parents=True, exist_ok=True)
            (directory / ".DS_Store").write_bytes(b"ignored")
            (directory / "obsolete.txt").write_text("old", encoding="utf-8")
        runner, _ = self._runner()
        result = run_local_release(self.root, run_id="ds-store", runner=runner)
        self.assertEqual("completed", result["outcome"])
        for directory in retained:
            self.assertEqual(
                b"ignored", (directory / ".DS_Store").read_bytes()
            )
            self.assertFalse((directory / "obsolete.txt").exists())
        self.assertTrue((self.root / kept).is_file())
        for target in (self.root, self.installed):
            self.assertFalse((target / removed).exists())

    def test_rejected_repeat_preserves_completed_receipt(self):
        runner, _ = self._runner()
        run_id = "retained-receipt"
        completed = run_local_release(self.root, run_id=run_id, runner=runner)
        self.assertEqual("completed", completed["outcome"], completed)
        receipt = self.root / completed["receipt_path"]
        original = receipt.read_bytes()

        rejected = run_local_release(self.root, run_id=run_id, runner=runner)
        self.assertEqual("failed", rejected["outcome"], rejected)
        report = self.root / rejected["report_path"]
        self.assertNotEqual(receipt, report)
        self.assertIn(
            "Simple local release failed", report.read_text(encoding="utf-8")
        )
        self.assertEqual(original, receipt.read_bytes())
        status = run_local_release(self.root, run_id=run_id, mode="status")
        self.assertEqual(
            ("completed", completed["receipt_path"]),
            (status["release_outcome"], status["report_path"]),
        )
        self.assertEqual(
            completed,
            run_local_release(
                self.root, run_id=run_id, runner=runner, resume=True
            ),
        )

    def test_start_failure_report_retains_diagnostic_notes(self):
        error = LocalReleaseError("local-release-container-exited")
        note = (
            'Local Release startup diagnostics: {"loopback_port":'
            '18092,"state":{"exit_code":137}}'
        )
        error.add_note(note)
        self.start_container.side_effect = error
        runner, _ = self._runner()
        result = run_local_release(
            self.root, run_id="failed-start", runner=runner
        )

        self.assertEqual(
            ("failed", "start_mcp"), (result["outcome"], result["failed_step"])
        )
        report = self.root / result["report_path"]
        self.assertIn(note, report.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
