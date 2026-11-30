"""Fresh build metadata is verified without changing source cache identity."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
import subprocess
import unittest

from ..group_5 import launcher_images_test_support as fixtures

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.image.image__shared import (
    ImageBuildProvenance,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.image_runtime.image_runtime__shared import (
    FINGERPRINT_LABEL,
    SCHEMA_LABEL,
    ImageError,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.docker__shared import (
    ImageManager,
)


def _display_tag_executor(executor):
    tagged, sources, inspections = set(), {}, {}

    def execute(argv, **kwargs):
        command = tuple(argv)
        if command[:3] == ("docker", "image", "tag"):
            tagged.add(command[-1])
            sources[command[-1]] = command[-2]
            return subprocess.CompletedProcess(argv, 0, "", "")
        if command[:3] == ("docker", "image", "inspect") and command[
            -1
        ].startswith("anechoic-runtime:"):
            tag = command[-1]
            if tag not in tagged:
                return subprocess.CompletedProcess(argv, 1, "", "")
            value = json.loads(inspections[sources[tag]])
            value[0]["RepoTags"] = [tag]
            return subprocess.CompletedProcess(argv, 0, json.dumps(value), "")
        if command[:3] == ("docker", "image", "ls") and command[-1].startswith(
            "anechoic-runtime:"
        ):
            return subprocess.CompletedProcess(argv, 0, "", "")
        result = executor(argv, **kwargs)
        if (
            command[:3] == ("docker", "image", "inspect")
            and result.returncode == 0
        ):
            inspections[command[-1]] = result.stdout
        return result

    return execute


class ImageProvenanceTests(fixtures.ImageFixture, unittest.TestCase):
    def setUp(self) -> None:
        fixtures.ImageFixture.setUp(self)
        self.source = self.source_fixture()
        self.temporary = self.fixture_root
        self.owner = ImageBuildProvenance(
            "c" * 64,
            "/owning-repository",
            ".anechoic_anechoic",
            "Named Project",
            "d" * 40,
        )

    def test_provenance_rejects_incomplete_ids_and_unsafe_owner_paths(
        self,
    ) -> None:
        for changes in (
            {"head_commit": "short"},
            {"project_id": "short"},
            {"project_root": "/owner/../other"},
            {"control_root": "../other"},
            {"project_name": " "},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                replace(self.owner, **changes)

    def test_visible_control_root_is_valid_provenance(self) -> None:
        owner = replace(self.owner, control_root="_anechoic_project")
        self.assertEqual(
            owner.labels()["org.anechoic.control_root"], "_anechoic_project"
        )
        with self.assertRaises(ValueError):
            replace(self.owner, control_root="_anechoic_")

    @staticmethod
    def _fresh_executor(labels, calls):
        def executor(
            argv: list[str], **kwargs: object
        ) -> subprocess.CompletedProcess[str]:
            calls.append(argv)
            if "ls" in argv:
                return subprocess.CompletedProcess(argv, 0, "", "")
            if "build" in argv:
                labels.update(
                    dict(
                        argv[index + 1].split("=", 1)
                        for index, value in enumerate(argv)
                        if value == "--label"
                    )
                )
                Path(argv[argv.index("--iidfile") + 1]).write_text(
                    fixtures.IMAGE_ID
                )
            inspection = [
                {
                    "Id": fixtures.IMAGE_ID,
                    "Created": "2026-10-21T14:15:16.987654321Z",
                    "RepoTags": [],
                    "Os": "linux",
                    "Architecture": "amd64",
                    "Config": {"Labels": labels},
                }
            ]
            return subprocess.CompletedProcess(
                argv, 0, json.dumps(inspection), ""
            )

        return executor

    def test_fresh_build_attaches_and_verifies_owner_name_and_head(
        self,
    ) -> None:
        labels: dict[str, str] = {}
        calls: list[list[str]] = []

        executor = self._fresh_executor(labels, calls)

        manager = ImageManager(
            self.source,
            executor=_display_tag_executor(executor),
            platform="linux/amd64",
            build_temp_root=self.temporary,
            build_provenance=self.owner,
            project_root=fixtures.APP.parents[2],
        )
        self.assertEqual(manager.resolve(), fixtures.IMAGE_ID)
        self.assertEqual(
            {key: labels[key] for key in self.owner.labels()},
            self.owner.labels(),
        )
        plain = ImageManager(
            self.source,
            platform="linux/amd64",
            project_root=fixtures.APP.parents[2],
        )
        self.assertEqual(manager.identity(), plain.identity())
        self.assertEqual(sum("build" in call for call in calls), 1)

    def test_cached_unlabelled_and_foreign_images_are_reused_without_claiming_owner(
        self,
    ) -> None:
        for metadata in ({}, {"org.anechoic.project": "f" * 64}):
            with self.subTest(metadata=metadata):
                calls: list[list[str]] = []
                manager = ImageManager(
                    self.source,
                    platform="linux/amd64",
                    build_provenance=self.owner,
                    project_root=fixtures.APP.parents[2],
                )
                labels = {
                    SCHEMA_LABEL: "1",
                    FINGERPRINT_LABEL: manager.identity().fingerprint,
                    (
                        "org.opencontainers.image.version"
                    ): fixtures.FRAMEWORK_VERSION,
                    **metadata,
                }

                def executor(
                    argv: list[str], **kwargs: object
                ) -> subprocess.CompletedProcess[str]:
                    calls.append(argv)
                    output = (
                        fixtures.IMAGE_ID
                        if "ls" in argv
                        else json.dumps(
                            [
                                {
                                    "Id": fixtures.IMAGE_ID,
                                    "Created": "2026-10-21T14:15:16.987654321Z",
                                    "RepoTags": [],
                                    "Os": "linux",
                                    "Architecture": "amd64",
                                    "Config": {"Labels": labels},
                                }
                            ]
                        )
                    )
                    return subprocess.CompletedProcess(argv, 0, output, "")

                manager.executor = _display_tag_executor(executor)
                self.assertEqual(manager.resolve(), fixtures.IMAGE_ID)
                self.assertFalse(any("build" in call for call in calls))
                self.assertNotIn("org.anechoic.source.head_commit", labels)

    @staticmethod
    def _missing_label_executor(labels):
        def executor(
            argv: list[str], **kwargs: object
        ) -> subprocess.CompletedProcess[str]:
            if "ls" in argv:
                return subprocess.CompletedProcess(argv, 0, "", "")
            if "build" in argv:
                labels.update(
                    dict(
                        argv[index + 1].split("=", 1)
                        for index, value in enumerate(argv)
                        if value == "--label"
                    )
                )
                labels.pop("org.anechoic.source.head_commit")
                Path(argv[argv.index("--iidfile") + 1]).write_text(
                    fixtures.IMAGE_ID
                )
            return subprocess.CompletedProcess(
                argv,
                0,
                json.dumps(
                    [
                        {
                            "Id": fixtures.IMAGE_ID,
                            "Created": "2026-10-21T14:15:16.987654321Z",
                            "RepoTags": [],
                            "Os": "linux",
                            "Architecture": "amd64",
                            "Config": {"Labels": labels},
                        }
                    ]
                ),
                "",
            )

        return executor

    def test_fresh_build_with_missing_provenance_label_is_refused(
        self,
    ) -> None:
        labels: dict[str, str] = {}

        executor = self._missing_label_executor(labels)

        manager = ImageManager(
            self.source,
            executor=_display_tag_executor(executor),
            platform="linux/amd64",
            build_temp_root=self.temporary,
            build_provenance=self.owner,
            project_root=fixtures.APP.parents[2],
        )
        with self.assertRaises(ImageError) as raised:
            manager.resolve()
        self.assertEqual(raised.exception.code, "BUILD_FAILED")


if __name__ == "__main__":
    unittest.main()
