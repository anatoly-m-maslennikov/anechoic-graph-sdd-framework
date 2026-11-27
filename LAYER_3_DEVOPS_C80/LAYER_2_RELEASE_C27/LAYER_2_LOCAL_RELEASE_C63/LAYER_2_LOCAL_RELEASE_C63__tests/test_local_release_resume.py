"""Test Local Release resume through its public entry point."""

from __future__ import annotations

import json
import os
import subprocess
import unittest
from unittest.mock import patch

from . import _local_release_resume_support as admission
from ._local_release_resume_support import ResumeCases
from ._resume_container_support import running_container

from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    read_release_selection,
)
from LAYER_2_LOCAL_RELEASE_C63 import (
    local_release_package_phases as package_phases,
)
from LAYER_2_LOCAL_RELEASE_C63.LAYER_2_LOCAL_RELEASE_C63__shared import (
    run_local_release,
)
from .LAYER_2_LOCAL_RELEASE_C63__tests__shared import SimpleReleaseFixture


class LocalReleaseResumeTests(
    ResumeCases, SimpleReleaseFixture, unittest.TestCase
):
    run_id = "resumable-release"

    def release(self, runner, *, resume=False, **options):
        return run_local_release(
            self.root,
            run_id=self.run_id,
            runner=runner,
            resume=resume,
            **options,
        )

    def failed_gate(self, runner, phase):
        def run(argv, cwd):
            observed = runner(argv, cwd)
            if self.gate(argv) == phase:
                return subprocess.CompletedProcess(
                    argv, 1, "fixture test failure", ""
                )
            return observed

        return run

    @staticmethod
    def gate(argv):
        if "--phase" in argv:
            return argv[argv.index("--phase") + 1]
        return None

    def gates(self, calls):
        return [
            phase for argv in calls if (phase := self.gate(argv)) is not None
        ]

    def assert_same_candidate_version(self, expected):
        self.assertIn('version = "0.4.1.1"', expected)
        self.assertEqual(expected, (self.root / "version.toml").read_text())

    def git(self, *args, check=True):
        return subprocess.run(
            (
                "git",
                "-c",
                "core.hooksPath=/dev/null",
                "-c",
                "commit.gpgSign=false",
                *args,
            ),
            cwd=self.root,
            capture_output=True,
            text=True,
            check=check,
        )

    def running_container_fixture(self):
        runner, calls = self._runner()
        row = {}

        def run(argv, cwd):
            return running_container(self, runner, row, argv, cwd)

        return run, calls, row

    def test_resume_reuses_static_after_functional_failure_and_keeps_version(
        self,
    ):
        runner, calls = self._runner()
        failed = self.release(
            self.failed_gate(runner, "functional"), image_mode="existing"
        )
        self.assertEqual(
            ("failed", "functional_tests"),
            (failed["outcome"], failed["failed_step"]),
            failed,
        )
        self.assertEqual(
            ["preflight", "static", "functional"], self.gates(calls)
        )
        self.start_container.assert_not_called()
        self.image_factory.assert_not_called()
        version = (self.root / "version.toml").read_text()

        runner, calls = self._runner()
        result = self.release(runner, resume=True)

        self.assertEqual("completed", result["outcome"], result)
        self.assertEqual("existing", result["image_mode"])
        self.assertEqual(
            ["functional", "image-tests", "canary"], self.gates(calls)
        )
        self.assert_same_candidate_version(version)
        self.start_container.assert_called_once()

    def test_resume_after_version_write_keeps_the_already_selected_version(
        self,
    ):
        replace = os.replace

        def interrupt_after_write(source, target, **kwargs):
            replace(source, target, **kwargs)
            if target == self.root / "version.toml":
                raise KeyboardInterrupt

        runner, calls = self._runner()
        with patch("os.replace", side_effect=interrupt_after_write):
            interrupted = self.release(runner)
        self.assertEqual(
            ("failed", "bump_candidate_version", "KeyboardInterrupt"),
            (
                interrupted["outcome"],
                interrupted["failed_step"],
                interrupted["error_type"],
            ),
            interrupted,
        )
        self.assertEqual(["preflight"], self.gates(calls))
        version = (self.root / "version.toml").read_text()

        calls.clear()
        result = self.release(runner, resume=True)

        self.assertEqual("completed", result["outcome"], result)
        self.assertEqual(
            ["static", "functional", "image-tests", "canary"],
            self.gates(calls),
        )
        self.assert_same_candidate_version(version)

    def test_resume_rebuilds_changed_package_before_repeating_image_gate(self):
        runner, calls = self._runner()
        failed = self.release(self.failed_gate(runner, "image-tests"))
        self.assertEqual(
            ("failed", "verify_candidate_image"),
            (failed["outcome"], failed["failed_step"]),
            failed,
        )
        state = (
            self.root
            / f".anechoic_runtime/simple_local_release/runs/{self.run_id}/"
            "state.json"
        )
        package = (
            self.root / json.loads(state.read_text())["staging"] / "package"
        )
        (package / "version.toml").write_text("changed after preparation\n")
        version = (self.root / "version.toml").read_text()

        runner, calls = self._runner()
        with patch.object(
            package_phases, "build_package", wraps=package_phases.build_package
        ) as build:
            result = self.release(runner, resume=True)

        self.assertEqual("completed", result["outcome"], result)
        build.assert_called_once()
        self.assertEqual(["image-tests", "canary"], self.gates(calls))
        self.assert_same_candidate_version(version)
        installed_package = self.runtime / "simple_local_release/package"
        self.assertEqual(
            version, (installed_package / "version.toml").read_text()
        )

    def _interrupt_delivery(self):
        runner, _ = self._runner()
        copy_tree = package_phases._copy_tree
        incomplete = self.installed / self.native_sources[0].relative_to(
            self.control
        )

        def interrupt_copy(source, target, **options):
            copy_tree(source, target, **options)
            if target == self.installed:
                incomplete.unlink()
                raise KeyboardInterrupt

        with patch.object(
            package_phases, "_copy_tree", side_effect=interrupt_copy
        ):
            copied = self.release(runner)
        self.assertEqual(
            "copy_product_to_installed_framework",
            copied["failed_step"],
            copied,
        )
        self.assertFalse(incomplete.exists())

        real_install = package_phases._install_bootstrap
        with patch.object(
            package_phases, "_install_bootstrap", side_effect=KeyboardInterrupt
        ):
            interrupted = self.release(runner, resume=True)
        self.assertEqual(
            ("failed", "install_project_runtime", "KeyboardInterrupt"),
            (
                interrupted["outcome"],
                interrupted["failed_step"],
                interrupted["error_type"],
            ),
            interrupted,
        )
        self.assertEqual(
            self.native_sources[0].read_bytes(), incomplete.read_bytes()
        )
        self.start_container.assert_not_called()
        self.assertFalse((self.runtime / "start_mcp.py").exists())
        installed_package = self.runtime / "simple_local_release/package"
        target = installed_package / "version.toml"
        version = (self.root / "version.toml").read_text()
        self.assertEqual(version, target.read_text())

        return runner, version, target, real_install

    def test_interrupted_copies_and_install_resume_before_start(self):
        runner, version, target, real_install = self._interrupt_delivery()

        runner, calls = self._runner()
        with (
            patch.object(
                package_phases, "_install_bootstrap", wraps=real_install
            ) as install,
            patch.object(
                package_phases,
                "copy_product",
                wraps=package_phases.copy_product,
            ) as copy,
        ):
            result = self.release(runner, resume=True)

        self.assertEqual("completed", result["outcome"], result)
        self.assertEqual([], self.gates(calls))
        install.assert_called_once()
        copy.assert_not_called()
        self.assertEqual(version, target.read_text())
        self.assertTrue((self.runtime / "start_mcp.py").is_file())
        self.assertEqual(
            "keep = true\n", (self.runtime / "config.toml").read_text()
        )
        self.assert_same_candidate_version(version)
        self.start_container.assert_called_once()

    def test_duplicate_run_id_requires_resume_before_any_new_release_work(
        self,
    ):
        runner, _ = self._runner()
        failed = self.release(self.failed_gate(runner, "functional"))
        self.assertEqual("functional_tests", failed["failed_step"], failed)
        version = (self.root / "version.toml").read_text()

        runner, calls = self._runner()
        duplicate = self.release(runner)

        self.assertEqual("failed", duplicate["outcome"], duplicate)
        self.assertEqual("local-release-run-id-exists", duplicate["error"])
        self.assertFalse(
            any(
                argv[:2] in {("git", "add"), ("git", "commit")}
                for argv in calls
            )
        )
        self.assertEqual([], self.gates(calls))
        self.assert_same_candidate_version(version)
        resumed = self.release(runner, resume=True)
        self.assertEqual("completed", resumed["outcome"], resumed)
        self.assertEqual(
            ["functional", "image-tests", "canary"], self.gates(calls)
        )

    def test_changed_manifest_target_rejects_resume_before_release_effects(
        self,
    ):
        runner, _ = self._runner()
        failed = self.release(self.failed_gate(runner, "functional"))
        self.assertEqual("functional_tests", failed["failed_step"], failed)
        version = (self.root / "version.toml").read_text()
        manifest = read_release_selection(self.root).manifest_path
        manifest.write_text(manifest.read_text().replace("12345", "12346"))

        runner, calls = self._runner()
        result = self.release(runner, resume=True)

        self.assertEqual("failed", result["outcome"], result)
        self.assertIn(
            result["error"],
            {
                "local-release-resume-port-changed",
                "local-release-resume-binding-changed",
            },
        )
        self.assert_same_candidate_version(version)
        self.assertEqual([], self.gates(calls))
        self.assertFalse(
            any(
                argv[:2] in {("git", "add"), ("git", "commit")}
                for argv in calls
            )
        )
        self.start_container.assert_not_called()
        self.image_factory.assert_not_called()


setattr(
    LocalReleaseResumeTests,
    admission.missing_run.__name__,
    admission.missing_run,
)
