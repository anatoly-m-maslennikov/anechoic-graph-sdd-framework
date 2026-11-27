"""Test Local Release without Docker or package installation."""

from __future__ import annotations

import subprocess
import stat
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from ._simple_release_order_cases import ImageOrderCases
from ._simple_release_source_suite_cases import SourceSuiteCases


from LAYER_2_LOCAL_RELEASE_C63 import (  # noqa: E402
    local_release_package_phases as package_phases,
)
from LAYER_2_LOCAL_RELEASE_C63.LAYER_2_LOCAL_RELEASE_C63__shared import (
    run_local_release,
)  # noqa: E402


from .LAYER_2_LOCAL_RELEASE_C63__tests__shared import SimpleReleaseFixture


class SimpleLocalReleaseTests(
    ImageOrderCases, SourceSuiteCases, SimpleReleaseFixture, unittest.TestCase
):
    def test_package_byte_or_mode_drift_refuses_before_installed_clear(self):
        prepare = package_phases._prepare_package
        for field in ("bytes", "mode"):
            with self.subTest(field=field):

                def tamper(*args, field=field, **kwargs):
                    expected = prepare(*args, **kwargs)
                    path = args[2] / "uv.lock"
                    if field == "bytes":
                        path.write_bytes(path.read_bytes() + b"drift")
                    else:
                        path.chmod(
                            0o600
                            if stat.S_IMODE(path.stat().st_mode) != 0o600
                            else 0o644
                        )
                    return expected

                runner, _ = self._runner()
                with patch.object(package_phases, "_prepare_package", tamper):
                    result = run_local_release(
                        self.root,
                        run_id=f"tampered-package-{field}",
                        runner=runner,
                    )
                self.assertEqual("failed", result["outcome"])
                self.assertEqual(
                    "prepare_candidate_image", result["failed_step"]
                )
                self.image_factory.assert_not_called()
                self.assertEqual(
                    "obsolete", (self.installed / "old.txt").read_text()
                )

    def test_unreadable_package_subtree_refuses_before_replacement(self):
        blocked = (
            self.root
            / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/"
            "blocked"
        )
        blocked.mkdir()
        (blocked / "required.py").write_bytes(b"required payload")
        runtime_package = self.runtime / "simple_local_release/package"
        skill = self.root / ".agents/skills/ane"
        for target in (runtime_package, skill):
            target.mkdir(parents=True)
            (target / "old.txt").write_bytes(b"previous payload")
        runner, calls = self._runner()
        blocked.chmod(0)
        try:
            result = run_local_release(
                self.root, run_id="unreadable-package", runner=runner
            )
        finally:
            blocked.chmod(0o700)
        self.assertEqual("failed", result["outcome"])
        self.assertEqual("validate_gate_inputs", result["failed_step"])
        self.image_factory.assert_not_called()
        self.assertEqual("obsolete", (self.installed / "old.txt").read_text())
        for target in (runtime_package, skill):
            self.assertEqual(
                b"previous payload", (target / "old.txt").read_bytes()
            )
        self.start_container.assert_not_called()

    def test_staging_is_run_private_and_verified_before_replacement(self):
        prepare = package_phases._prepare_package
        stages = []
        other_control = self.root / "_anechoic_other"
        other_control.mkdir()
        (other_control / "private.txt").write_text("private")

        def capture(root, product, package, **kwargs):
            self.assertTrue(
                package.is_relative_to(
                    root / ".anechoic_tmp/simple_local_release"
                )
            )
            self.assertTrue(package.parent.name.startswith("private-"))
            self.assertEqual(
                "obsolete", (self.installed / "old.txt").read_text()
            )
            stages.append(package)
            result = prepare(root, product, package, **kwargs)
            self.assertFalse((package / "_anechoic_other").exists())
            return result

        runner, _ = self._runner()
        with patch.object(package_phases, "_prepare_package", capture):
            result = run_local_release(
                self.root, run_id="private", runner=runner
            )
        self.assertEqual("completed", result["outcome"])
        self.assertEqual(1, len(stages))
        self.assertFalse(stages[0].exists())
        self.assertFalse((self.root / ".anechoic_install").exists())

    def test_functional_failure_stops_before_build_install_and_production_tag(
        self,
    ):
        runner, calls = self._runner()

        def fail_functional(argv, cwd):
            result = runner(argv, cwd)
            if (
                "--phase" in argv
                and argv[argv.index("--phase") + 1] == "functional"
            ):
                return subprocess.CompletedProcess(
                    argv, 1, "", "functional checks failed"
                )
            return result

        with patch.object(package_phases, "build_package") as build_package:
            result = run_local_release(
                self.root, run_id="functional-failed", runner=fail_functional
            )
        self.assertEqual(
            ("failed", "functional_tests"),
            (result["outcome"], result["failed_step"]),
        )
        phases = [
            argv[argv.index("--phase") + 1]
            for argv in calls
            if "--phase" in argv
        ]
        self.assertEqual(["preflight", "static", "functional"], phases)
        build_package.assert_not_called()
        self.image_factory.assert_not_called()
        self.image.mark_production_image.assert_not_called()
        self.start_container.assert_not_called()
        self.assertEqual("obsolete", (self.installed / "old.txt").read_text())
        report = (self.root / result["report_path"]).read_text()
        self.assertIn("Stopped at: `functional_tests`", report)
        self.assertIn("Test scope: `static and functional`", report)
        self.assertIn("functional checks failed", report)

    def test_failed_candidate_canary_preserves_the_installed_release(self):
        runner, calls = self._runner()

        def fail_canary(argv, cwd):
            result = runner(argv, cwd)
            if (
                "--phase" in argv
                and argv[argv.index("--phase") + 1] == "canary"
            ):
                return subprocess.CompletedProcess(
                    argv, 1, "", "canary failed"
                )
            return result

        result = run_local_release(
            self.root, run_id="canary-failed", runner=fail_canary
        )
        self.assertEqual(
            ("failed", "verify_candidate_canary"),
            (result["outcome"], result["failed_step"]),
        )
        self.assertIsNone(result["canary_endpoint"])
        self.assertEqual("obsolete", (self.installed / "old.txt").read_text())
        self.start_container.assert_not_called()
        self.assertFalse(
            any(argv[:3] == ("docker", "image", "rm") for argv in calls)
        )
        self.assertIn(
            "canary failed", (self.root / result["report_path"]).read_text()
        )

    def test_changed_package_stops_canary_and_preserves_installation(self):
        runner, calls = self._runner()

        def mutate_package(argv, cwd):
            result = runner(argv, cwd)
            if (
                "--phase" in argv
                and argv[argv.index("--phase") + 1] == "image-tests"
            ):
                package = self.image_factory.call_args.args[0]
                (package / "unverified.txt").write_text("new package input")
            return result

        result = run_local_release(
            self.root, run_id="candidate-changed", runner=mutate_package
        )
        self.assertEqual(
            ("failed", "verify_candidate_canary"),
            (result["outcome"], result["failed_step"]),
        )
        self.assertIn(
            "local-release-package-verification-failed",
            (self.root / result["report_path"]).read_text(),
        )
        self.assertFalse(
            any(
                "--phase" in argv
                and argv[argv.index("--phase") + 1] == "canary"
                for argv in calls
            )
        )
        self.assertEqual("obsolete", (self.installed / "old.txt").read_text())
        self.start_container.assert_not_called()

    def test_image_preparation_failure_preserves_previous_installation(self):
        runtime_package = self.runtime / "simple_local_release/package"
        skill = self.root / ".agents/skills/ane"
        for target in (runtime_package, skill):
            target.mkdir(parents=True)
            (target / "old.txt").write_bytes(b"previous payload")
        self.image.resolve.side_effect = RuntimeError("image unavailable")
        runner, calls = self._runner()
        with (
            patch(
                "LAYER_2_LOCAL_RELEASE_C63.local_release_runner.cleanup_"
                "stopped_containers"
            ) as stopped_cleanup,
            patch(
                "LAYER_2_LOCAL_RELEASE_C63.local_release_runner.cleanup_"
                "obsolete_images"
            ) as image_cleanup,
        ):
            result = run_local_release(
                self.root, run_id="image-failed", runner=runner
            )
        self.assertEqual("failed", result["outcome"])
        self.assertEqual("prepare_candidate_image", result["failed_step"])
        stopped_cleanup.assert_not_called()
        image_cleanup.assert_not_called()
        self.assertEqual("obsolete", (self.installed / "old.txt").read_text())
        self.assertEqual(
            b"previous payload", (runtime_package / "old.txt").read_bytes()
        )
        self.assertEqual(b"previous payload", (skill / "old.txt").read_bytes())
        self.start_container.assert_not_called()

    def test_packaged_fingerprint_mismatch_preserves_previous_installation(
        self,
    ):
        runtime_package = self.runtime / "simple_local_release/package"
        runtime_package.mkdir(parents=True)
        (runtime_package / "old.txt").write_bytes(b"previous payload")
        self.image.identity.side_effect = [
            SimpleNamespace(fingerprint="b" * 64),
            SimpleNamespace(fingerprint="c" * 64),
        ]
        runner, calls = self._runner()
        result = run_local_release(
            self.root, run_id="package-mismatch", runner=runner
        )
        self.assertEqual("failed", result["outcome"])
        self.assertEqual("prepare_candidate_image", result["failed_step"])
        self.assertEqual("obsolete", (self.installed / "old.txt").read_text())
        self.assertEqual(
            b"previous payload", (runtime_package / "old.txt").read_bytes()
        )
        self.start_container.assert_not_called()


if __name__ == "__main__":
    unittest.main()
