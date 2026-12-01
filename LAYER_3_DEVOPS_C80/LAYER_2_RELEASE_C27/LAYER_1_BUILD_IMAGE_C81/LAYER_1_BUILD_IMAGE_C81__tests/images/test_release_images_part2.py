"""Verify release image admission and immutable Docker identities."""

import os
import shutil
import subprocess
from unittest.mock import patch

from LAYER_1_BUILD_IMAGE_C81 import release_images as images
from LAYER_1_BUILD_IMAGE_C81 import runtime_build


from ._release_image_fixture import ReleaseImageFixture


class ReleaseImagesTests(ReleaseImageFixture):
    def test_build_only_uses_checkout_and_cleans_staging(self):
        provenance = {**self.provenance, "project_root": str(self.package)}

        def manager(
            source,
            temporary,
            *,
            project_root,
            build_provenance,
            source_provider,
            build_log_run,
        ):
            (temporary / ".DS_Store").touch()
            self.manager = images.ImageManager(
                source,
                project_root=project_root,
                build_temp_root=temporary,
                build_provenance=build_provenance,
                executor=self.docker,
                source_provider=source_provider,
                build_log_run=build_log_run,
            )
            return self.manager

        with (
            patch.object(
                runtime_build, "read_release_selection", return_value=object()
            ),
            patch.object(
                runtime_build,
                "release_image_provenance",
                return_value=provenance,
            ),
            patch.object(
                runtime_build,
                "_native_release_sources",
                side_effect=lambda _: {
                    p.relative_to(self.package): p
                    for layer in (
                        "LAYER_1_META_ONTOLOGY_C9",
                        "LAYER_2_META_METHODOLOGY_C58",
                    )
                    for p in (self.package / layer).rglob("*.md")
                },
            ),
            patch.object(runtime_build, "_image_manager", side_effect=manager),
        ):
            result = runtime_build.build_image(self.package, run_id="build-1")
        self._assert_build_result(result)
        archive = self.package / ".anechoic_runtime/logs/local_release/build-1"
        self.assertEqual(len(tuple(archive.glob("build-*.log"))), 1)
        metadata = next(archive.glob("build-*.log.json")).read_text()
        self.assertIn(self.image, metadata)

    def _assert_build_result(self, result):
        self.assertEqual(result["outcome"], "completed")
        self.assertEqual(result["image_id"], self.image)
        self.assertEqual(
            result["fingerprint"],
            self.labels["org.anechoic.runtime.fingerprint"],
        )
        self.assertEqual(result["version"], "1.2.3")
        timing = result["image_timings"]
        self.assertEqual(1, timing["cache_hits"])
        self.assertEqual(1.2, timing["export_seconds"])
        self.assertGreaterEqual(
            timing["prepare_seconds"], timing["docker_build_seconds"]
        )
        prune, build = self.commands[:2]
        self.assertEqual(
            prune[0],
            [
                "docker",
                "buildx",
                "prune",
                "--force",
                "--min-free-space",
                "2GB",
            ],
        )
        self.assertEqual(build[0][:2], ["docker", "build"])
        self.assertIn("--progress=plain", build[0])
        self.assertEqual(prune[1:], build[1:])
        self.assertEqual(
            list(
                (self.package / ".anechoic_tmp/build/runtime_images").iterdir()
            ),
            [],
        )
        self.assertEqual(
            self.tags, {"anechoic-runtime:test-" + self.image[7:]}
        )

    def test_failed_docker_build_retains_merged_output(self):
        self.make_manager()
        previous = self.manager.executor
        output_fd = None

        def fail_build(argv, **kwargs):
            nonlocal output_fd
            if argv[:2] == ["docker", "build"]:
                output_fd = kwargs["stdout"].fileno()
                kwargs["stdout"].write(b"build output before failure\n")
                return subprocess.CompletedProcess(argv, 1)
            return previous(argv, **kwargs)

        self.manager.build_log_run = "failed-build"
        self.manager.executor = fail_build
        with (
            patch(
                "LAYER_1_BUILD_IMAGE_C81.release_logs.os.fsync", wraps=os.fsync
            ) as sync,
            self.assertRaisesRegex(
                RuntimeError, "Docker image operation failed"
            ),
        ):
            self.manager.resolve(use_packaged_assets=True)
        self.assertIsNotNone(output_fd)
        sync.assert_any_call(output_fd)
        archive = (
            self.manager.project_root
            / ".anechoic_runtime/logs/local_release/failed-build"
        )
        log = next(archive.glob("build-*.log"))
        self.assertEqual("build output before failure\n", log.read_text())

    def test_build_only_cleans_staging_after_failure(self):
        provenance = {**self.provenance, "project_root": str(self.package)}
        with (
            patch.object(
                runtime_build, "read_release_selection", return_value=object()
            ),
            patch.object(
                runtime_build,
                "release_image_provenance",
                return_value=provenance,
            ),
            patch.object(
                runtime_build,
                "_image_manager",
                side_effect=RuntimeError("failed"),
            ),
        ):
            with self.assertRaises(RuntimeError):
                runtime_build.build_image(self.package, run_id="build-1")
        self.assertEqual(
            list(
                (self.package / ".anechoic_tmp/build/runtime_images").iterdir()
            ),
            [],
        )

    def test_prune_failure_prevents_build(self):
        manager = self.make_manager()

        def fail_prune(argv, **kwargs):
            if argv[:3] == ["docker", "buildx", "prune"]:
                return subprocess.CompletedProcess(argv, 1)
            return self.docker(argv, **kwargs)

        manager.executor = fail_prune
        with self.assertRaisesRegex(
            RuntimeError, "Docker image operation failed"
        ):
            manager.resolve()
        self.assertEqual([], self.build_args)

    def test_build_and_installed_admission_bind_exact_package_and_labels(self):
        manager = self.make_manager()
        fingerprint = manager.identity(use_packaged_assets=True).fingerprint
        self.assertEqual(self.image, manager.resolve(use_packaged_assets=True))
        self.assertEqual(
            fingerprint, self.labels["org.anechoic.runtime.fingerprint"]
        )
        self.assertEqual(
            self.provenance["project_id"], self.labels["org.anechoic.project"]
        )
        installed = self.root / "installed"
        shutil.copytree(self.package, installed)
        manager = self.make_manager(installed, provenance=False)
        self.commands.clear()
        self.assertEqual(
            self.image,
            manager.resolve(explicit_id=self.image, build_if_missing=False),
        )
        self.assertFalse(
            any(
                command[0][:3] == ["docker", "buildx", "prune"]
                for command in self.commands
            )
        )
        (
            installed
            / "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine/uv.lock"
        ).write_text("changed")
        with self.assertRaises(RuntimeError):
            manager.resolve(explicit_id=self.image, build_if_missing=False)
