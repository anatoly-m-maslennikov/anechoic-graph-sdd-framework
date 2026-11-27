"""Local Release cases for changed source inputs."""

import shutil

from unittest.mock import patch

from LAYER_2_LOCAL_RELEASE_C63.LAYER_2_LOCAL_RELEASE_C63__shared import (
    run_local_release,
)


class NativeReleaseCases:
    def test_native_manifest_change_stops_before_product_replacement(self):
        runner, _ = self._runner()

        def change_manifest(argv, cwd):
            if argv[0] == "uv":
                path = self.control / "AN-S-001-PROJECT_MANIFEST--declare.md"
                path.write_text(
                    path.read_text() + "\nchanged\n", encoding="utf-8"
                )
            return runner(argv, cwd)

        with (
            patch(
                "LAYER_2_LOCAL_RELEASE_C63.local_release_recovery._build_"
                "predecessor",
                return_value=None,
            ),
            patch(
                "LAYER_2_LOCAL_RELEASE_C63.local_release_runner._launcher_"
                "image",
                return_value=None,
            ),
        ):
            result = run_local_release(
                self.root, run_id="native-changed", runner=change_manifest
            )
        self.assertEqual(
            ("failed", "validate_project_selection"),
            (result["outcome"], result["failed_step"]),
        )
        self.assertEqual("obsolete", (self.product / "old.txt").read_text())

    def test_native_existing_mode_keeps_the_functional_test_gate(self):
        runner, calls = self._runner()
        with (
            patch(
                "LAYER_2_LOCAL_RELEASE_C63.local_release_recovery._build_"
                "predecessor",
                return_value=None,
            ),
            patch(
                "LAYER_2_LOCAL_RELEASE_C63.local_release_runner._launcher_"
                "image",
                side_effect=[None, self.image_id],
            ),
        ):
            result = run_local_release(
                self.root,
                run_id="native-existing",
                runner=runner,
                image_mode="existing",
            )
        self.assertEqual("completed", result["outcome"], result)
        gates = [
            call
            for call in calls
            if any(arg.endswith("test_suite__pub.py") for arg in call)
        ]
        self.assertEqual(
            ["preflight", "static", "functional", "image-tests", "canary"],
            [argv[argv.index("--phase") + 1] for argv in gates],
        )
        self.assertNotIn("--candidate-image", gates[1])

    def test_native_source_change_stops_before_product_replacement(self):
        runner, _ = self._runner()
        original_copy = shutil.copy2
        changed = next(iter(self._native_sources().values()))

        def mutate_after_copy(source, destination, *args, **kwargs):
            result = original_copy(source, destination, *args, **kwargs)
            if source == changed:
                changed.write_text("changed", encoding="utf-8")
            return result

        with (
            patch(
                "LAYER_2_LOCAL_RELEASE_C63.local_release_recovery._build_"
                "predecessor",
                return_value=None,
            ),
            patch(
                "LAYER_2_LOCAL_RELEASE_C63.local_release_runner._launcher_"
                "image",
                return_value=None,
            ),
            patch(
                "LAYER_2_LOCAL_RELEASE_C63.local_release_package_phases."
                "shutil.copy2",
                side_effect=mutate_after_copy,
            ),
        ):
            result = run_local_release(
                self.root, run_id="native-source-change", runner=runner
            )
        self.assertEqual(
            ("failed", "copy_active_sources"),
            (result["outcome"], result["failed_step"]),
        )
        self.assertEqual("obsolete", (self.product / "old.txt").read_text())
        self.assertIn(
            'version = "0.4.1.1"', (self.root / "version.toml").read_text()
        )
