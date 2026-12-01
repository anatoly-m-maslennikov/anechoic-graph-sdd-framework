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
        self.port = 12345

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
        if argv[4] == "{{json .}}":
            return json.dumps(
                {
                    **row,
                    "Id": argv[-1],
                    "NetworkSettings": {
                        "Ports": {
                            "8092/tcp": [
                                {
                                    "HostIp": "127.0.0.1",
                                    "HostPort": str(self.port),
                                }
                            ]
                        }
                    },
                    "HostConfig": {"PortBindings": {}},
                    "Mounts": [
                        {
                            "Type": "volume",
                            "Name": "anechoic-framework-db",
                            "Destination": "/var/lib/anechoic",
                            "RW": True,
                        },
                        {
                            "Type": "bind",
                            "Source": str(self.root),
                            "Destination": "/project",
                            "RW": True,
                        },
                    ],
                }
            )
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


class PreGateRetentionTests(unittest.TestCase):
    def setUp(self):
        from types import SimpleNamespace
        from LAYER_2_LOCAL_RELEASE_C63.release_cleanup import (
            retire_before_gates,
        )

        self.root = Path(
            self.enterContext(tempfile.TemporaryDirectory())
        ).resolve()
        self.selection = SimpleNamespace(
            root=self.root,
            instance_id="d" * 64,
            control_relative=Path(".anechoic_anechoic"),
            manifest_path=self.root / "manifest",
            manifest_ref="manifest@1",
        )
        self.retire = retire_before_gates
        self.docker = DockerFixture(self.root, project_id="d" * 64)
        self.docker.add(
            "a",
            Image=CURRENT,
            State={"Running": True, "Status": "running", "ExitCode": 0},
        )
        self.previous = "sha256:" + "b" * 64
        self.docker.images[self.previous] = "b" * 64
        self.history = (
            self.root
            / ".anechoic_runtime/simple_local_release/ready-images.json"
        )
        self.history.parent.mkdir(parents=True)
        self.history.write_text(
            json.dumps(
                {"project_id": "d" * 64, "images": [CURRENT, self.previous]}
            )
        )
        self.runs = self.history.parent / "runs"
        self.runs.mkdir()
        self.plan = {
            "functional_suite": "off",
            "test_gates": [
                "preflight tests",
                "static tests",
                "dev e2e canary",
                "verify candidate canary",
            ],
        }
        binding = [
            str(self.root),
            "d" * 64,
            ".anechoic_anechoic",
            "manifest",
            "manifest@1",
        ]
        self.journal(
            "previous",
            binding=binding,
            result={
                "outcome": "completed",
                "evidence": {
                    "readiness": "healthy",
                    "image_id": self.previous,
                },
            },
        )
        self.journal(
            "current",
            binding=binding,
            delivery_seen={"run_id": "previous"},
            result={
                "outcome": "completed",
                "evidence": {"readiness": "healthy", "image_id": CURRENT},
            },
        )
        current_path = self.runs / "current" / "state.json"
        current_data = json.loads(current_path.read_text())
        current_data["result"]["evidence"].update(
            container_id="a" * 64,
            port=12345,
            fingerprint="a" * 64,
            endpoint="http://127.0.0.1:12345/anechoic/mcp",
        )
        current_path.write_text(json.dumps(current_data))
        (self.history.parent / "delivery.json").write_text(
            json.dumps({"run_id": "current"})
        )
        self.journal("run1")

    def journal(self, name, **changes):
        path = self.runs / name / "state.json"
        path.parent.mkdir()
        path.write_text(
            json.dumps(
                {
                    **self.plan,
                    "schema": 3,
                    "run_id": name,
                    "binding": [],
                    "options": ["refresh", None],
                    "done": [],
                    "working": None,
                    "logs": {},
                    "proofs": {},
                    **changes,
                }
            )
        )
        return path

    def production(self, digit):
        identifier, image = self.docker.add(digit)
        self.docker.image_tags[image] = ["anechoic-runtime:prod-" + image[7:]]
        return identifier, image

    def run_retention(self):
        self.retire(
            self.root,
            self.selection,
            CURRENT,
            CURRENT,
            "cleanup",
            self.docker.run,
        )

    def test_removes_only_proven_old_production_after_archiving(self):
        identifier, old = self.production("1")
        candidate_id, candidate = self.production("2")
        self.journal(
            "run2", image_id=candidate, delivery_seen={"run_id": "superseded"}
        )
        foreign_id, foreign = self.production("3")
        self.docker.containers[foreign_id]["Config"]["Labels"][
            "org.anechoic.project"
        ] = "other"
        self.docker.image_owner_labels[foreign]["org.anechoic.project"] = (
            "other"
        )
        foreign_unreferenced_id, foreign_unreferenced = self.production("8")
        self.docker.containers.pop(foreign_unreferenced_id)
        self.docker.image_owner_labels[foreign_unreferenced][
            "org.anechoic.project"
        ] = "other"
        failed_id, failed = self.production("9")
        self.journal("failed", image_id=failed, result={"outcome": "failed"})
        previous_id, _ = self.docker.add("b")
        other_running_id, other_running = self.production("c")
        self.docker.containers[other_running_id]["Config"]["Labels"][
            "org.anechoic.project"
        ] = "other"
        self.docker.containers[other_running_id]["State"] = {
            "Running": True,
            "Status": "running",
            "ExitCode": 0,
        }
        self.docker.image_owner_labels[other_running][
            "org.anechoic.project"
        ] = "other"
        running_id, running = self.production("4")
        self.docker.containers[running_id]["State"] = {
            "Running": True,
            "Status": "running",
            "ExitCode": 0,
        }
        alias_id, alias = self.production("5")
        self.docker.image_tags[alias].append("other:alias")
        self.run_retention()
        self.assertNotIn(identifier, self.docker.containers)
        self.assertNotIn(old, self.docker.images)
        self.assertTrue(
            {
                candidate_id,
                foreign_id,
                running_id,
                alias_id,
                failed_id,
                previous_id,
                other_running_id,
            }
            <= self.docker.containers.keys()
        )
        self.assertTrue(
            {
                CURRENT,
                self.previous,
                candidate,
                foreign,
                foreign_unreferenced,
                failed,
                other_running,
                running,
                alias,
            }
            <= self.docker.images.keys()
        )
        calls = self.docker.calls
        self.assertLess(
            next(
                i
                for i, c in enumerate(calls)
                if c[1:3] == ("container", "logs")
            ),
            next(
                i for i, c in enumerate(calls) if c[1:3] == ("container", "rm")
            ),
        )
        self.assertLess(
            next(
                i for i, c in enumerate(calls) if c[1:3] == ("container", "rm")
            ),
            next(i for i, c in enumerate(calls) if c[1:3] == ("image", "rm")),
        )
        self.run_retention()
        self.assertEqual(
            sum(c[1:3] == ("image", "rm") for c in self.docker.calls), 1
        )

    def test_export_or_removal_failure_preserves_container_and_image(self):
        for command in (
            ("docker", "container", "logs"),
            ("docker", "container", "rm"),
        ):
            with self.subTest(command=command):
                identifier, image = self.production("6")
                self.docker.fail = command
                self.run_retention()
                self.assertIn(identifier, self.docker.containers)
                self.assertIn(image, self.docker.images)
                self.docker.containers.pop(identifier)
                self.docker.images.pop(image)
                self.docker.fail = None

    def test_missing_or_ambiguous_evidence_prevents_removal(self):
        identifier, image = self.production("7")
        for content in (
            None,
            {"project_id": "d" * 64, "images": [CURRENT]},
            {"project_id": "other", "images": [CURRENT, self.previous]},
        ):
            if content is None:
                self.history.unlink(missing_ok=True)
            else:
                self.history.write_text(json.dumps(content))
            self.run_retention()
            self.assertIn(identifier, self.docker.containers)
            self.assertIn(image, self.docker.images)
        self.history.write_text(
            json.dumps(
                {"project_id": "d" * 64, "images": [CURRENT, self.previous]}
            )
        )
        self.journal("bad", image_id="invalid")
        self.run_retention()
        self.assertIn(identifier, self.docker.containers)
        self.assertIn(image, self.docker.images)

    def test_unhealthy_or_missing_ready_journal_defers_cleanup(self):
        identifier, image = self.production("e")
        current = self.runs / "current" / "state.json"
        data = json.loads(current.read_text())
        data["result"]["evidence"]["readiness"] = "unknown"
        current.write_text(json.dumps(data))
        self.run_retention()
        self.assertIn(identifier, self.docker.containers)
        self.assertIn(image, self.docker.images)
        current.unlink()
        self.run_retention()
        self.assertIn(identifier, self.docker.containers)
        self.assertIn(image, self.docker.images)

    def test_wrong_port_or_missing_container_evidence_defers(self):
        identifier, image = self.production("e")
        self.docker.port = 12346
        self.run_retention()
        self.assertIn(identifier, self.docker.containers)
        self.assertIn(image, self.docker.images)
        self.docker.port = 12345
        current = self.runs / "current" / "state.json"
        data = json.loads(current.read_text())
        data["result"]["evidence"].pop("container_id")
        current.write_text(json.dumps(data))
        self.run_retention()
        self.assertIn(identifier, self.docker.containers)
        self.assertIn(image, self.docker.images)

    def test_repeated_current_release_follows_lineage_to_previous(self):
        identifier, image = self.production("e")
        current = self.runs / "current" / "state.json"
        data = json.loads(current.read_text())
        repeat = self.journal(
            "repeat",
            **{
                k: v
                for k, v in data.items()
                if k
                not in {
                    "run_id",
                    "schema",
                    "binding",
                    "options",
                    "done",
                    "working",
                    "logs",
                    "proofs",
                }
            },
        )
        repeated = json.loads(repeat.read_text())
        repeated["binding"] = data["binding"]
        repeat.write_text(json.dumps(repeated))
        data["delivery_seen"] = {"run_id": "repeat"}
        current.write_text(json.dumps(data))
        self.run_retention()
        self.assertNotIn(identifier, self.docker.containers)
        self.assertNotIn(image, self.docker.images)

    def test_cyclic_ready_lineage_defers_cleanup(self):
        identifier, image = self.production("e")
        current = self.runs / "current" / "state.json"
        data = json.loads(current.read_text())
        data["delivery_seen"] = {"run_id": "current"}
        current.write_text(json.dumps(data))
        self.run_retention()
        self.assertIn(identifier, self.docker.containers)
        self.assertIn(image, self.docker.images)

    def test_interrupted_candidate_without_identity_defers_cleanup(self):
        identifier, image = self.production("e")
        self.journal("interrupted", working="prepare candidate image")
        self.run_retention()
        self.assertIn(identifier, self.docker.containers)
        self.assertIn(image, self.docker.images)

    def test_failed_image_removal_is_reported_and_can_retry(self):
        identifier, image = self.production("e")
        self.docker.fail = ("docker", "image", "rm")
        self.run_retention()
        self.assertNotIn(identifier, self.docker.containers)
        self.assertIn(image, self.docker.images)
        self.docker.fail = None
        self.run_retention()
        self.assertNotIn(image, self.docker.images)
