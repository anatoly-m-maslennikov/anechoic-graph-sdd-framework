"""Obsolete cleanup is integrated around the native installed launcher."""

import subprocess
from pathlib import Path
import unittest
from unittest.mock import patch

from LAYER_3_LOCAL_RELEASE_C63.LAYER_3_LOCAL_RELEASE_C63__tests.cleanup import (
    _launcher_cleanup_cases as cases,
)
from LAYER_3_LOCAL_RELEASE_C63.LAYER_3_LOCAL_RELEASE_C63__tests.cleanup import (
    test_release_cleanup as docker_tests,
)
from LAYER_3_LOCAL_RELEASE_C63.LAYER_3_LOCAL_RELEASE_C63__tests.simple import (
    test_simple_local_release as local_tests,
)
from LAYER_3_LOCAL_RELEASE_C63.LAYER_3_LOCAL_RELEASE_C63__shared import (
    run_local_release,
)
from LAYER_2_RUNTIME_IMAGES_C81.input_selection.input_selection__shared import (
    read_release_selection,
)
from LAYER_2_RUNTIME_IMAGES_C81.LAYER_2_RUNTIME_IMAGES_C81__shared import (
    LocalReleaseError,
)


class LocalReleaseCleanupTests(cases.LauncherCleanupCases, unittest.TestCase):
    @staticmethod
    def _successful_host_command(
        argv: tuple[str, ...],
    ) -> subprocess.CompletedProcess[str]:
        output = (
            "d" * 40
            if argv[:2] == ("git", "rev-parse")
            else "ANECHOIC_CANARY_ENDPOINT http://127.0.0.1:49152/anechoic/mcp\n"
            if any(Path(part).name == "test_suite__pub.py" for part in argv)
            and "--phase" in argv
            and argv[argv.index("--phase") + 1] == "canary"
            else ""
        )
        return subprocess.CompletedProcess(argv, 0, output, "")

    def fixture(
        self,
    ) -> tuple[
        local_tests.SimpleLocalReleaseTests, docker_tests.DockerFixture
    ]:
        fixture = local_tests.SimpleLocalReleaseTests("runTest")
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        startup = patch(
            "LAYER_3_LOCAL_RELEASE_C63.local_release_runner.start_container",
            return_value="http://127.0.0.1:18092/anechoic/mcp",
        )
        fixture.startup = startup.start()
        self.addCleanup(startup.stop)
        project_id = read_release_selection(fixture.root).instance_id
        return fixture, docker_tests.DockerFixture(fixture.root, project_id)

    def _launcher_image(self, fixture, before: str | None, after: str | None):
        from LAYER_3_LOCAL_RELEASE_C63 import local_release_runner

        original = local_release_runner._launcher_image
        runtime_package = fixture.runtime / "simple_local_release/package"

        def read(selection):
            observed = original(selection)
            if observed is not None:
                return observed
            return after if runtime_package.is_dir() else before

        return read

    def _assert_prior_replacement(
        self, calls, docker, identifier: str, prior_image: str
    ) -> None:
        self.assertNotIn(identifier, docker.containers)
        stop = next(
            index
            for index, argv in enumerate(calls)
            if argv[1:3] == ("container", "stop")
        )
        remove = next(
            index
            for index, argv in enumerate(calls)
            if argv[1:3] == ("container", "rm")
        )
        launch = next(
            index for index, argv in enumerate(calls) if argv == ("launch",)
        )
        inspect = next(
            index
            for index, argv in enumerate(calls)
            if argv[1:3] == ("image", "inspect") and argv[-1] == prior_image
        )
        self.assertLess(inspect, stop)
        self.assertLess(stop, remove)
        self.assertLess(remove, launch)

    def test_all_stopped_predecessors_removed_before_launch_images_after_launch(
        self,
    ) -> None:
        fixture, docker = self.fixture()
        _, first_image = docker.add("1")
        _, second_image = docker.add("2")
        _, third_image = docker.add("3")
        order: list[str] = []

        def runner(
            argv: tuple[str, ...], root: Path
        ) -> subprocess.CompletedProcess[str]:
            if argv[0] == "docker":
                order.append(" ".join(argv[1:3]))
                return docker.run(argv, root)
            return self._successful_host_command(argv)

        def launch(*args, **kwargs):
            self.assertEqual(docker.containers, {})
            order.append("launch")
            return "http://127.0.0.1:18092/anechoic/mcp"

        fixture.startup.side_effect = launch
        with (
            patch(
                "LAYER_3_LOCAL_RELEASE_C63.local_release_runner._launcher_image",
                side_effect=self._launcher_image(
                    fixture, None, fixture.image_id
                ),
            ),
        ):
            result = run_local_release(
                fixture.root, run_id="cleanup", runner=runner
            )
        self._assert_cleanup_order(result, order, docker, third_image)

    def _assert_cleanup_order(self, result, order, docker, third_image):
        self.assertEqual(result["outcome"], "completed", result)
        self.assertEqual(order.count("container rm"), 3)
        self.assertEqual(order.count("image rm"), 1)
        self.assertEqual(
            {third_image},
            {
                argv[-1]
                for argv in docker.calls
                if argv[1:3] == ("image", "rm")
            },
        )
        self.assertFalse(
            any(
                argv[1:3] in {("image", "prune"), ("system", "prune")}
                for argv in docker.calls
            )
        )
        self.assertLess(order.index("container rm"), order.index("launch"))
        self.assertGreater(order.index("image rm"), order.index("launch"))

    def test_failed_start_fails_before_image_cleanup(self) -> None:
        fixture, docker = self.fixture()
        orphan = "sha256:" + "f" * 64
        docker.images[orphan] = "f" * 64

        def runner(
            argv: tuple[str, ...], root: Path
        ) -> subprocess.CompletedProcess[str]:
            if argv[0] == "docker":
                return docker.run(argv, root)
            return self._successful_host_command(argv)

        fixture.startup.side_effect = LocalReleaseError("start failed")
        with (
            patch(
                "LAYER_3_LOCAL_RELEASE_C63.local_release_runner._launcher_image",
                return_value=None,
            ),
        ):
            result = run_local_release(
                fixture.root, run_id="first-install", runner=runner
            )
        self.assertEqual(
            ("failed", "start_mcp"), (result["outcome"], result["failed_step"])
        )
        self.assertFalse(
            any(
                argv[1:3] in {("image", "ls"), ("image", "rm")}
                for argv in docker.calls
            )
        )

    def test_existing_current_image_container_is_reused_without_stop_or_removal(
        self,
    ) -> None:
        fixture, docker = self.fixture()
        docker.add(
            "1",
            Image=fixture.image_id,
            State={"Running": True, "Status": "running"},
        )

        def runner(
            argv: tuple[str, ...], root: Path
        ) -> subprocess.CompletedProcess[str]:
            if argv[:2] == ("docker", "ps"):
                return subprocess.CompletedProcess(
                    argv, 0, "\n".join(docker.containers), ""
                )
            if argv[0] == "docker":
                return docker.run(argv, root)
            return self._successful_host_command(argv)

        with (
            patch(
                "LAYER_3_LOCAL_RELEASE_C63.local_release_runner._launcher_image",
                return_value=fixture.image_id,
            ),
        ):
            result = run_local_release(
                fixture.root, run_id="reuse", runner=runner
            )
        self._assert_current_reused(result, fixture, docker)

    def _assert_current_reused(self, result, fixture, docker):
        self.assertEqual(
            result["outcome"], "completed", (result, docker.calls)
        )
        self.assertEqual(len(docker.containers), 1)
        self.assertEqual(
            fixture.startup.call_args.kwargs["existing_container"],
            next(iter(docker.containers)),
        )
        self.assertFalse(
            any(
                argv[1:3]
                in {
                    ("container", "stop"),
                    ("container", "rm"),
                    ("image", "rm"),
                }
                for argv in docker.calls
            )
        )

    def _other_port_containers(self, docker):
        unrelated, _ = docker.add(
            "1", Config={"Labels": {"org.anechoic.project": docker.project_id}}
        )
        isolated, _ = docker.add(
            "2",
            State={"Running": True, "Status": "running"},
            Ports={"8092/tcp": [{"HostIp": "127.0.0.1", "HostPort": "12346"}]},
        )
        return {unrelated, isolated}

    def test_prior_port_owner_is_replaced_before_candidate_launch(self):
        fixture, docker = self.fixture()
        identifier, prior_image = docker.add(
            "b", State={"Running": True, "Status": "running"}
        )
        retained = self._other_port_containers(docker)
        self.assertNotEqual(prior_image, fixture.image_id)
        self.assertEqual("b" * 64, fixture.image.identity().fingerprint)
        calls: list[tuple[str, ...]] = []

        def runner(
            argv: tuple[str, ...], root: Path
        ) -> subprocess.CompletedProcess[str]:
            calls.append(argv)
            if argv[:2] == ("docker", "ps"):
                return subprocess.CompletedProcess(
                    argv, 0, "\n".join(docker.containers), ""
                )
            if argv[0] == "docker":
                return docker.run(argv, root)
            return self._successful_host_command(argv)

        def launch(*args, **kwargs):
            self.assertEqual(retained, docker.containers.keys())
            self.assertEqual(fixture.image_id, args[2])
            calls.append(("launch",))
            return "http://127.0.0.1:18092/anechoic/mcp"

        fixture.startup.side_effect = launch
        with patch(
            "LAYER_3_LOCAL_RELEASE_C63.local_release_runner._launcher_image",
            side_effect=self._launcher_image(
                fixture, prior_image, fixture.image_id
            ),
        ):
            result = run_local_release(
                fixture.root, run_id="replace-same-fingerprint", runner=runner
            )
        self.assertEqual(
            "completed_with_cleanup_pending",
            result["outcome"],
            (result, docker.calls),
        )
        self.assertNotIn(("docker", "image", "rm", prior_image), docker.calls)
        self._assert_prior_replacement(calls, docker, identifier, prior_image)


if __name__ == "__main__":
    unittest.main()
