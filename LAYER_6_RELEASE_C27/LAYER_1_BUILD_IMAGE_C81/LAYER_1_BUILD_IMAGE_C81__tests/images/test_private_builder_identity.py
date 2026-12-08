"""Check private image build routing without a Docker daemon."""

import hashlib
import json
import subprocess
from unittest.mock import patch

from ._release_image_fixture import ReleaseImageFixture


class PrivateBuilderTests(ReleaseImageFixture):
    def setUp(self):
        super().setUp()
        self.config = self.root / "docker"
        self.buildx = self.config / "buildx"
        (self.buildx / "instances").mkdir(parents=True)
        registry = {
            "Name": "task",
            "Driver": "docker-container",
            "Nodes": [{"Name": "task-node", "Endpoint": "private"}],
        }
        raw = json.dumps(registry).encode()
        (self.buildx / "instances" / "task").write_bytes(raw)
        self.binding = {
            "name": "task",
            "node": "task-node",
            "endpoint": "private",
            "container_id": "a" * 64,
            "daemon_id": "daemon",
            "buildx_config": str(self.buildx),
            "docker_config": str(self.config),
            "registry_sha256": hashlib.sha256(raw).hexdigest(),
            "owner_label": "owned",
            "image_id": "sha256:" + "b" * 64,
            "started_at": "start",
        }
        self.env = patch.dict(
            "os.environ",
            {"DOCKER_CONFIG": str(self.config), "DOCKER_CONTEXT": "private"},
            clear=True,
        )
        self.env.start()
        self.addCleanup(self.env.stop)
        self.actual_commands = []
        self.make_manager(
            executor=self.private_docker, private_builder=self.binding
        )

    def private_docker(self, argv, **kwargs):
        self.actual_commands.append(tuple(argv))
        if argv[:2] == ["docker", "info"]:
            kwargs["stdout"].write(b"daemon\n")
        elif argv[:3] == ["docker", "container", "inspect"]:
            kwargs["stdout"].write(
                json.dumps(
                    [
                        {
                            "Id": "a" * 64,
                            "Name": "/buildx_buildkit_task-node",
                            "Image": "sha256:" + "b" * 64,
                            "State": {"Running": True, "StartedAt": "start"},
                            "Config": {
                                "Labels": {
                                    "org.anechoic.qualification.solve": "owned"
                                }
                            },
                        }
                    ]
                ).encode()
            )
        elif argv[:3] == ["docker", "buildx", "build"]:
            self.assertEqual(argv[3:6], ["--builder", "task", "--load"])
            return super().docker(["docker", "build", *argv[6:]], **kwargs)
        else:
            return super().docker(argv, **kwargs)
        return subprocess.CompletedProcess(argv, 0)

    def test_build_and_cleanup_do_not_prune_and_bind_builder(self):
        self.assertEqual(
            self.manager.resolve(use_packaged_assets=True), self.image
        )
        self.manager.prune_build_cache()
        self.assertEqual(
            sum(
                c[:3] == ("docker", "buildx", "build")
                for c in self.actual_commands
            ),
            1,
        )
        self.assertFalse(
            any(
                c[:3] == ("docker", "buildx", "prune")
                for c in self.actual_commands
            )
        )
        self.assertFalse(
            any(c[:2] == ("docker", "build") for c in self.actual_commands)
        )

    def test_missing_or_changed_registry_fails_before_build(self):
        path = self.buildx / "instances" / "task"
        for content in (b"changed", None):
            if content is None:
                path.unlink()
            else:
                path.write_bytes(content)
            self.actual_commands.clear()
            with self.assertRaises(RuntimeError):
                self.manager.resolve(use_packaged_assets=True)
            self.assertFalse(
                any(
                    c[:3] == ("docker", "buildx", "build")
                    for c in self.actual_commands
                )
            )
            self.assertFalse(
                any(
                    c[:3] == ("docker", "buildx", "prune")
                    for c in self.actual_commands
                )
            )

    def test_changed_or_stopped_container_is_refused(self):
        original = self.private_docker

        def changed(argv, **kwargs):
            if argv[:3] == ["docker", "container", "inspect"]:
                kwargs["stdout"].write(
                    json.dumps(
                        [
                            {
                                "Id": "a" * 64,
                                "Name": "/buildx_buildkit_task-node",
                                "Image": "sha256:" + "b" * 64,
                                "State": {
                                    "Running": False,
                                    "StartedAt": "different",
                                },
                                "Config": {
                                    "Labels": {
                                        "org.anechoic.qualification.solve": "owned"
                                    }
                                },
                            }
                        ]
                    ).encode()
                )
                return subprocess.CompletedProcess(argv, 0)
            return original(argv, **kwargs)

        self.manager.executor = changed
        with self.assertRaisesRegex(
            RuntimeError, "private builder identity changed"
        ):
            self.manager.resolve(use_packaged_assets=True)
        self.assertFalse(
            any(
                c[:3] == ("docker", "buildx", "build")
                for c in self.actual_commands
            )
        )

    def test_identity_change_during_build_is_an_error(self):
        original = self.private_docker

        def changed(argv, **kwargs):
            result = original(argv, **kwargs)
            if argv[:3] == ["docker", "buildx", "build"]:
                (self.buildx / "instances" / "task").write_text("changed")
            return result

        self.manager.executor = changed
        with self.assertRaisesRegex(
            RuntimeError, "private builder identity changed"
        ):
            self.manager.resolve(use_packaged_assets=True)
        self.assertFalse(
            any(
                c[:3] == ("docker", "buildx", "prune")
                for c in self.actual_commands
            )
        )
