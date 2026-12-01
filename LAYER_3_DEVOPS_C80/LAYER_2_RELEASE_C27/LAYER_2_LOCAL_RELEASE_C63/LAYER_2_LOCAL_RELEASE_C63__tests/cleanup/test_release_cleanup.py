"""Cleanup uses exact ownership and immutable IDs, without a Docker daemon."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from LAYER_2_LOCAL_RELEASE_C63.release_cleanup import (  # noqa: E402
    cleanup_obsolete_images,
    cleanup_stopped_containers,
)
from LAYER_1_BUILD_IMAGE_C81.LAYER_1_BUILD_IMAGE_C81__shared import (  # noqa: E402
    Cleanup,
    FINGERPRINT,
    SCHEMA,
)
from LAYER_2_LOCAL_RELEASE_C63.release_cleanup_images import (  # noqa: E402
    record_ready_images,
)

ROOT = Path("/project")
CURRENT = "sha256:" + "a" * 64
FINGER = "b" * 64


class ReadyImageHistoryTests(unittest.TestCase):
    def test_keeps_one_previous_deployment_and_ignores_reuse(self):
        images = tuple("sha256:" + digit * 64 for digit in "1234")
        with tempfile.TemporaryDirectory() as directory:
            history = Path(directory) / "ready-images.json"
            previous = None
            for index, current in enumerate(images):
                expected = tuple(reversed(images[:index]))[:1]
                self.assertEqual(
                    expected,
                    record_ready_images(history, "project", current, previous),
                )
                previous = current
            self.assertEqual(
                (images[2],),
                record_ready_images(history, "project", images[3], images[3]),
            )
            with self.assertRaisesRegex(ValueError, "history is invalid"):
                record_ready_images(history, "other", images[3], images[2])


class DockerFixture:
    def __init__(
        self, root: Path | None = None, project_id: str = "project"
    ) -> None:
        self.root = root if root is not None else ROOT
        self.project_id = project_id
        self.containers: dict[str, dict[str, object]] = {}
        self.images: dict[str, str] = {CURRENT: FINGER}
        self.image_tags: dict[str, list[str]] = {}
        self.image_owner_labels: dict[str, dict[str, str]] = {}
        self.references: set[str] = set()
        self.calls: list[tuple[str, ...]] = []
        self.fail: tuple[str, ...] | None = None

    def add(self, digit: str, **changes: object) -> tuple[str, str]:
        identifier, image = digit * 64, "sha256:" + digit * 64
        labels = {
            "org.anechoic.project": self.project_id,
            "org.anechoic.service": "mcp-http",
            "org.anechoic.control_root": ".anechoic_anechoic",
            "org.anechoic.host_project_root": str(self.root),
            FINGERPRINT: digit * 64,
        }
        row: dict[str, object] = {
            "Image": image,
            "State": {"Running": False, "Status": "exited", "ExitCode": 0},
            "Config": {"Labels": labels},
        }
        row.update(changes)
        self.containers[identifier] = row
        if row["Image"] == image:
            self.images[image] = digit * 64
            self.image_owner_labels[image] = {
                "org.anechoic.project": self.project_id,
                "org.anechoic.control_root": ".anechoic_anechoic",
                "org.anechoic.host_project_root": str(self.root),
            }
        return identifier, image

    def run(
        self, argv: tuple[str, ...], root: Path
    ) -> subprocess.CompletedProcess[str]:
        self.calls.append(argv)
        if self.fail is not None and argv[: len(self.fail)] == self.fail:
            return subprocess.CompletedProcess(argv, 1, "", "failure")
        output = {
            (
                "container",
                "logs",
            ): "2026-12-01T12:00:00Z exported runtime log\n"
        }.get(argv[1:3], "")
        if argv[1:3] == ("container", "ls"):
            output = self._listed_containers(argv)
        elif argv[1:3] == ("container", "inspect"):
            output = self._inspect_container(argv)
        elif argv[1:3] in {("container", "rm"), ("container", "stop")}:
            self._change_container(argv)
        elif argv[1:3] == ("image", "ls"):
            output = "\n".join(self.images)
        elif argv[1:3] == ("image", "inspect"):
            image = argv[-1]
            labels = {
                SCHEMA: "1",
                FINGERPRINT: self.images[image],
                **self.image_owner_labels.get(image, {}),
            }
            output = json.dumps(
                {
                    "Id": image,
                    "Config": {"Labels": labels},
                    "RepoTags": self.image_tags.get(image, []),
                }
            )
        elif argv[1:3] == ("image", "rm"):
            for image in tuple(self.images):
                tags = self.image_tags.get(image, [])
                if image in argv[3:] or (tags and set(tags) <= set(argv[3:])):
                    del self.images[image]
                    self.image_tags.pop(image, None)
        return subprocess.CompletedProcess(argv, 0, output, "")

    def _change_container(self, argv):
        identifier = argv[-1]
        if argv[2] == "rm":
            del self.containers[identifier]
        else:
            self.containers[identifier]["State"] = {
                "Running": False,
                "Status": "exited",
                "ExitCode": 0,
            }

    def _inspect_container(self, argv):
        row = self.containers[argv[-1]]
        if argv[4] == "{{json .State}}":
            return json.dumps(row["State"])
        if '"Ports":' in argv[4]:
            ports = {
                "8092/tcp": [{"HostIp": "127.0.0.1", "HostPort": "12345"}]
            }
            row = {"Ports": ports, **row}
        if '"ExitCode":' in argv[4]:
            row = {**row, "State": {**row["State"], "ExitCode": 0}}
        return json.dumps(row)

    def _listed_containers(self, argv):
        used = any(f"ancestor={image}" in argv for image in self.references)
        used = used or any(
            f"ancestor={row['Image']}" in argv
            for row in self.containers.values()
        )
        if "--no-trunc" in argv:
            return "\n".join(self.containers)
        return "in-use" if used else ""


class ReleaseCleanupTests(unittest.TestCase):
    def setUp(self):
        temporary = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch(__name__ + ".ROOT", Path(temporary).resolve()))

    def test_archive_contains_log_and_image_identity(self):
        docker = DockerFixture()
        identifier, image = docker.add("1")
        cleanup = self.sweep(docker)
        self.assertFalse(cleanup.pending)
        archive = ROOT / ".anechoic_runtime/logs/local_release/cleanup"
        path = next(archive.glob("*.log"))
        self.assertIn("exported runtime log", path.read_text())
        receipt = json.loads(path.with_suffix(".log.json").read_text())
        self.assertEqual(
            (receipt["container_id"], receipt["image_id"]), (identifier, image)
        )

    def test_failed_export_preserves_stopped_container(self):
        docker = DockerFixture()
        identifier, _ = docker.add("1")
        docker.fail = ("docker", "container", "logs")
        cleanup = self.sweep(docker)
        self.assertTrue(cleanup.pending)
        self.assertIn(identifier, docker.containers)
        self.assertFalse(
            any(call[1:3] == ("container", "rm") for call in docker.calls)
        )

    def sweep(self, docker: DockerFixture) -> Cleanup:
        return cleanup_stopped_containers(
            ROOT, "project", ".anechoic_anechoic", CURRENT, FINGER, docker.run
        )

    def test_multiple_obsolete_resources_and_unproven_orphans(self) -> None:
        docker = DockerFixture()
        _, first = docker.add("1")
        _, second = docker.add("2")
        orphan = "sha256:" + "f" * 64
        docker.images[orphan] = "f" * 64
        cleanup = self.sweep(docker)
        self.assertEqual(cleanup.images, {first, second})
        self.assertEqual(docker.containers, {})
        cleanup_obsolete_images(ROOT, CURRENT, FINGER, cleanup, docker.run)
        removed = {
            argv[-1] for argv in docker.calls if argv[1:3] == ("image", "rm")
        }
        self.assertEqual(removed, {first, second})
        self.assertTrue(cleanup.pending)
        self.assertTrue(
            any("ownership unproven" in note for note in cleanup.notes)
        )

    def test_same_fingerprint_noncandidate_stopped_container_is_removed(
        self,
    ) -> None:
        docker = DockerFixture()
        identifier, matching = docker.add("3")
        docker.images[matching] = FINGER
        cleanup = self.sweep(docker)
        self.assertNotIn(identifier, docker.containers)
        self.assertEqual(cleanup.images, {matching})
        self.assertFalse(cleanup.pending)

    def test_running_current_foreign_and_unknown_states_are_preserved(
        self,
    ) -> None:
        docker = DockerFixture()
        docker.add("1", State={"Running": True, "Status": "running"})
        docker.add("2", Image=CURRENT)
        docker.add("4", Config={"Labels": {"org.anechoic.project": "other"}})
        docker.add("5", State={"Running": False, "Status": "paused"})
        docker.add("6", State={"Running": "false", "Status": "exited"})
        cleanup = self.sweep(docker)
        self.assertEqual(len(docker.containers), 5)
        self.assertEqual(cleanup.images, set())
        self.assertTrue(cleanup.pending)
        self.assertEqual(
            sum(argv[1:3] == ("container", "rm") for argv in docker.calls),
            0,
        )

    def test_in_use_candidate_and_unowned_matching_fingerprint_images_are_preserved(
        self,
    ) -> None:
        docker = DockerFixture()
        _, used = docker.add("1")
        docker.references.add(used)
        matching = "sha256:" + "2" * 64
        docker.images[matching] = FINGER
        cleanup = Cleanup(images={used, CURRENT, matching})
        cleanup_obsolete_images(ROOT, CURRENT, FINGER, cleanup, docker.run)
        self.assertTrue(cleanup.pending)
        self.assertFalse(
            any(argv[1:3] == ("image", "rm") for argv in docker.calls)
        )

    def test_failed_discovery_inspection_and_removal_are_reported_without_retry(
        self,
    ) -> None:
        for command in (
            ("docker", "container", "ls"),
            ("docker", "container", "inspect"),
            ("docker", "image", "inspect"),
            ("docker", "container", "rm"),
        ):
            with self.subTest(command=command):
                docker = DockerFixture()
                docker.add("1")
                docker.fail = command
                cleanup = self.sweep(docker)
                self.assertTrue(cleanup.pending)
                self.assertEqual(len(docker.containers), 1)
                self.assertEqual(
                    sum(
                        argv[: len(command)] == command
                        for argv in docker.calls
                    ),
                    1,
                )

    def test_invalid_container_image_labels_are_retained_pending(self) -> None:
        docker = DockerFixture()
        identifier, image = docker.add("1")
        docker.images[image] = "invalid"
        cleanup = self.sweep(docker)
        self.assertIn(identifier, docker.containers)
        self.assertTrue(cleanup.pending)
        self.assertFalse(
            any(argv[1:3] == ("container", "rm") for argv in docker.calls)
        )

    def test_failed_image_removal_and_unproven_image_are_reported(
        self,
    ) -> None:
        for failed in (True, False):
            with self.subTest(failed=failed):
                docker = DockerFixture()
                _, old = docker.add("1")
                docker.containers.clear()
                if failed:
                    docker.fail = ("docker", "image", "rm")
                else:
                    docker.images[old] = "invalid"
                cleanup = Cleanup(images={old})
                cleanup_obsolete_images(
                    ROOT, CURRENT, FINGER, cleanup, docker.run
                )
                self.assertTrue(cleanup.pending)
                self.assertLessEqual(
                    sum(argv[1:3] == ("image", "rm") for argv in docker.calls),
                    1,
                )

    def test_docker_cleanup_uses_configured_timeout_and_no_force(self):
        with (
            patch(
                "LAYER_1_BUILD_IMAGE_C81.release_cleanup_identity.runtime_timeout",
                return_value=37,
            ) as timeout,
            patch(
                "LAYER_2_LOCAL_RELEASE_C63.release_cleanup.subprocess.run",
                return_value=subprocess.CompletedProcess([], 0, "", ""),
            ) as run,
        ):
            cleanup = cleanup_stopped_containers(
                ROOT, "project", ".anechoic_anechoic", CURRENT, FINGER
            )
        self.assertFalse(cleanup.pending)
        timeout.assert_called_once_with("request")
        self.assertEqual(run.call_args.kwargs["timeout"], 37)
        self.assertNotIn("--force", run.call_args.args[0])

    def test_post_smoke_repeat_does_not_retry_failed_container_removal(
        self,
    ) -> None:
        docker = DockerFixture()
        docker.add("1")
        docker.fail = ("docker", "container", "rm")
        cleanup = self.sweep(docker)
        cleanup_stopped_containers(
            ROOT,
            "project",
            ".anechoic_anechoic",
            CURRENT,
            FINGER,
            docker.run,
            cleanup=cleanup,
        )
        self.assertTrue(cleanup.pending)
        self.assertEqual(
            sum(argv[1:3] == ("container", "rm") for argv in docker.calls), 1
        )


if __name__ == "__main__":
    unittest.main()
