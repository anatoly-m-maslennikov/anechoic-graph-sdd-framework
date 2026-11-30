"""Golden contract for Project MCP image identity and admission."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import unittest


from ..group_5.launcher_images_test_support import ImageFixture
from ..group_4.launcher_image_build_cases import _ImageBuildCases
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.image_runtime.image_runtime__shared import (
    ImageError,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.docker__shared import (
    ImageManager,
)

APP = Path(__file__).resolve().parents[4]
DOCKER = APP / "docker"


IMAGE_ID = "sha256:" + "a" * 64
FRAMEWORK_VERSION = "0.4.4.9"


class ImageGoldenTests(_ImageBuildCases, ImageFixture, unittest.TestCase):
    def test_explicit_private_build_root_preserves_image_identity_and_contains_attempt(
        self,
    ) -> None:
        source = self.source_fixture()
        parent = self.fixture_root / "project-temp/run-private-images"
        parent.mkdir(parents=True)
        identity = self.manager(source, lambda *_a, **_k: None).identity()

        def executor(argv, **_kwargs):
            if "build" in argv:
                iid = Path(argv[argv.index("--iidfile") + 1])
                self.assertTrue(iid.is_relative_to(parent))
                iid.write_text(IMAGE_ID, encoding="ascii")
                return subprocess.CompletedProcess(argv, 0, "", "")
            if "ls" in argv:
                return subprocess.CompletedProcess(argv, 0, "", "")
            inspection = [
                {
                    "Id": IMAGE_ID,
                    "Created": "2026-10-21T14:15:16.987654321Z",
                    "RepoTags": [],
                    "Os": "linux",
                    "Architecture": "amd64",
                    "Config": {
                        "Labels": {
                            "org.anechoic.runtime.schema": "1",
                            (
                                "org.anechoic.runtime.fingerprint"
                            ): identity.fingerprint,
                            (
                                "org.opencontainers.image.version"
                            ): identity.version,
                        }
                    },
                }
            ]
            return subprocess.CompletedProcess(
                argv, 0, json.dumps(inspection), ""
            )

        manager = self.manager(source, executor)
        manager.build_temp_root = parent
        self.assertEqual(identity, manager.identity())
        self.assertEqual(IMAGE_ID, manager.resolve())
        self.assertEqual(1, len(list(parent.iterdir())))

    def test_explicit_missing_or_symlink_build_root_refuses_without_fallback(
        self,
    ) -> None:
        source = self.source_fixture()
        target = self.fixture_root / "real-temp"
        target.mkdir()
        alias = self.fixture_root / "alias-temp"
        alias.symlink_to(target, target_is_directory=True)
        for parent in (self.fixture_root / "missing-temp", alias):
            with self.subTest(parent=parent):
                calls = []

                def executor(argv, **_kwargs):
                    calls.append(tuple(argv))
                    return subprocess.CompletedProcess(argv, 0, "", "")

                manager = ImageManager(
                    source,
                    executor=executor,
                    uid=1000,
                    gid=1000,
                    platform="linux/amd64",
                    build_temp_root=parent,
                    project_root=APP.parents[2],
                )
                with self.assertRaises(ImageError) as raised:
                    manager.resolve()
                self.assertEqual("BUILD_FAILED", raised.exception.code)
                self.assertFalse(any("build" in argv for argv in calls))
        self.assertEqual([], list(target.iterdir()))

    def test_matching_image_requires_the_exact_schema_and_source_fingerprint_labels(
        self,
    ) -> None:
        source = self.source_fixture()
        expected = self.manager(source, lambda *_a, **_k: None).identity()
        calls = []

        def executor(argv, **_kwargs):
            calls.append(tuple(argv))
            if "ls" in argv:
                return subprocess.CompletedProcess(
                    argv, 0, IMAGE_ID + "\n", ""
                )
            labels = {
                "org.anechoic.runtime.schema": "1",
                "org.anechoic.runtime.fingerprint": expected.fingerprint,
                "org.opencontainers.image.version": expected.version,
            }
            inspection = json.dumps(
                [
                    {
                        "Id": IMAGE_ID,
                        "Created": "2026-10-21T14:15:16.987654321Z",
                        "RepoTags": [],
                        "Os": "linux",
                        "Architecture": "amd64",
                        "Config": {"Labels": labels},
                    }
                ]
            )
            return subprocess.CompletedProcess(argv, 0, inspection, "")

        resolved = self.manager(source, executor).resolve(
            build_if_missing=False
        )
        self.assertEqual(IMAGE_ID, resolved)
        flattened = " ".join(" ".join(call) for call in calls)
        self.assertIn("label=org.anechoic.runtime.schema=1", flattened)
        self.assertIn(
            f"label=org.anechoic.runtime.fingerprint={expected.fingerprint}",
            flattened,
        )
        self.assertNotIn(" build ", f" {flattened} ")

    def test_untagged_matching_image_is_reused_without_building(self) -> None:
        source = self.source_fixture()
        identity = self.manager(source, lambda *_a, **_k: None).identity()
        calls = []

        def executor(argv, **_kwargs):
            calls.append(tuple(argv))
            if "ls" in argv:
                output = IMAGE_ID + "\n" if "--all" in argv else ""
                return subprocess.CompletedProcess(argv, 0, output, "")
            self.assertIn("inspect", argv)
            inspection = json.dumps(
                [
                    {
                        "Id": IMAGE_ID,
                        "Created": "2026-10-21T14:15:16.987654321Z",
                        "RepoTags": [],
                        "Os": "linux",
                        "Architecture": "amd64",
                        "Config": {
                            "Labels": {
                                "org.anechoic.runtime.schema": "1",
                                (
                                    "org.anechoic.runtime.fingerprint"
                                ): identity.fingerprint,
                                (
                                    "org.opencontainers.image.version"
                                ): FRAMEWORK_VERSION,
                            }
                        },
                    }
                ]
            )
            return subprocess.CompletedProcess(argv, 0, inspection, "")

        self.assertEqual(
            IMAGE_ID,
            self.manager(source, executor).resolve(build_if_missing=False),
        )
        self.assertFalse(any("build" in call for call in calls))
        self.assertFalse(any("prune" in call for call in calls))

    def test_mutable_or_stale_explicit_images_refuse_without_docker_build(
        self,
    ) -> None:
        calls = []

        def executor(argv, **kwargs):
            calls.append((tuple(argv), kwargs))
            return subprocess.CompletedProcess(argv, 0, "", "")

        manager = self.manager(self.source_fixture(), executor)
        for value in ("anechoic-runtime:local", "sha256:" + "b" * 64):
            with (
                self.subTest(value=value),
                self.assertRaises(ImageError) as raised,
            ):
                manager.resolve(explicit_id=value)
            self.assertEqual("IMAGE_REFUSED", raised.exception.code)
        self.assertFalse(any("build" in command for command, _kwargs in calls))

    def test_no_build_refuses_missing_matching_image_and_default_build_failure_is_attributable(
        self,
    ) -> None:
        source = self.source_fixture()

        def empty_lookup(argv, **_kwargs):
            return subprocess.CompletedProcess(argv, 0, "", "")

        manager = self.manager(source, empty_lookup)
        with self.assertRaises(ImageError) as refused:
            manager.resolve(build_if_missing=False)
        self.assertEqual("IMAGE_REFUSED", refused.exception.code)

        calls = []

        def failed_build(argv, **_kwargs):
            calls.append(tuple(argv))
            if "build" in argv:
                return subprocess.CompletedProcess(
                    argv, 1, "", "safe builder failure"
                )
            return subprocess.CompletedProcess(argv, 0, "", "")

        with self.assertRaises(ImageError) as failed:
            self.manager(source, failed_build).resolve()
        self.assertEqual("BUILD_FAILED", failed.exception.code)
        self.assertTrue(any("build" in command for command in calls))

    def test_default_build_captures_iidfile_and_reinspects_linux_amd64_image(
        self,
    ) -> None:
        source = self.source_fixture()
        initial = self.manager(source, lambda *_a, **_k: None).identity()
        calls = []

        def executor(argv, **_kwargs):
            argv = tuple(argv)
            calls.append(argv)
            if "ls" in argv:
                return subprocess.CompletedProcess(argv, 0, "", "")
            if "build" in argv:
                iidfile = Path(argv[argv.index("--iidfile") + 1])
                iidfile.write_text(IMAGE_ID + "\n", encoding="utf-8")
                return subprocess.CompletedProcess(argv, 0, "", "")
            inspection = json.dumps(
                [
                    {
                        "Id": IMAGE_ID,
                        "Created": "2026-10-21T14:15:16.987654321Z",
                        "RepoTags": [],
                        "Os": "linux",
                        "Architecture": "amd64",
                        "Config": {
                            "Labels": {
                                "org.anechoic.runtime.schema": "1",
                                (
                                    "org.anechoic.runtime.fingerprint"
                                ): initial.fingerprint,
                                (
                                    "org.opencontainers.image.version"
                                ): FRAMEWORK_VERSION,
                            }
                        },
                    }
                ]
            )
            return subprocess.CompletedProcess(argv, 0, inspection, "")

        self.assertEqual(IMAGE_ID, self.manager(source, executor).resolve())
        build = next(command for command in calls if "build" in command)
        self.assertIn("--iidfile", build)
        self.assertIn("--platform", build)
        self.assertIn("linux/amd64", build)
        inspections = [command for command in calls if "inspect" in command]
        self.assertTrue(inspections, calls)
        self.assertTrue(any(IMAGE_ID in command for command in inspections))
