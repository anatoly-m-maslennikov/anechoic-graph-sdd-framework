"""Cleanup test scenarios sharing the release fixture."""

from pathlib import Path
import subprocess
from unittest.mock import patch

from LAYER_2_LOCAL_RELEASE_C63.LAYER_2_LOCAL_RELEASE_C63__shared import (
    run_local_release,
)


class CleanupScenarios:
    def _all_stopped_predecessors(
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
                "LAYER_2_LOCAL_RELEASE_C63.local_release_runner._launcher_"
                "image",
                side_effect=self._launcher_image(
                    fixture, None, fixture.image_id
                ),
            ),
        ):
            result = run_local_release(
                fixture.root, run_id="cleanup", runner=runner
            )
        self.assertEqual(result["outcome"], "completed", result)
        self._assert_cleanup_order(docker, order, third_image)

    def _assert_cleanup_order(self, docker, order, third_image):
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

    def _reuse_current_image(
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
                "LAYER_2_LOCAL_RELEASE_C63.local_release_runner._launcher_"
                "image",
                return_value=fixture.image_id,
            ),
        ):
            result = run_local_release(
                fixture.root, run_id="reuse", runner=runner
            )
        self.assertEqual(
            result["outcome"], "completed", (result, docker.calls)
        )
        self._assert_reused(fixture, docker)

    def _assert_reused(self, fixture, docker):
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

    def _replace_prior_image(
        self,
    ) -> None:
        fixture, docker = self.fixture()
        identifier, prior_image = docker.add(
            "b", State={"Running": True, "Status": "running"}
        )
        self.assertNotEqual(prior_image, fixture.image_id)
        self.assertEqual("b" * 64, fixture.image.identity().fingerprint)
        calls: list[tuple[str, ...]] = []

        def runner(
            argv: tuple[str, ...], root: Path
        ) -> subprocess.CompletedProcess[str]:
            calls.append(argv)
            if argv[:2] == ("docker", "ps"):
                return subprocess.CompletedProcess(argv, 0, identifier, "")
            if argv[0] == "docker":
                return docker.run(argv, root)
            return self._successful_host_command(argv)

        def launch(*args, **kwargs):
            self.assertNotIn(identifier, docker.containers)
            self.assertEqual(fixture.image_id, args[2])
            calls.append(("launch",))
            return "http://127.0.0.1:18092/anechoic/mcp"

        fixture.startup.side_effect = launch
        with (
            patch(
                "LAYER_2_LOCAL_RELEASE_C63.local_release_runner._launcher_"
                "image",
                side_effect=self._launcher_image(
                    fixture, prior_image, fixture.image_id
                ),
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

    def test_post_smoke_does_not_retry_failed_prior_running_container_removal(
        self,
    ) -> None:
        fixture, docker = self.fixture()
        identifier, image = docker.add(
            "1", State={"Running": True, "Status": "running"}
        )
        docker.fail = ("docker", "container", "rm")

        def runner(
            argv: tuple[str, ...], root: Path
        ) -> subprocess.CompletedProcess[str]:
            if argv[:2] == ("docker", "ps"):
                return subprocess.CompletedProcess(argv, 0, identifier, "")
            if argv[1:3] == ("container", "stop"):
                docker.containers[identifier]["State"] = {
                    "Running": False,
                    "Status": "exited",
                }
            if argv[0] == "docker":
                return docker.run(argv, root)
            return self._successful_host_command(argv)

        with (
            patch(
                "LAYER_2_LOCAL_RELEASE_C63.local_release_runner._launcher_"
                "image",
                side_effect=self._launcher_image(
                    fixture, image, fixture.image_id
                ),
            ),
        ):
            result = run_local_release(
                fixture.root, run_id="prior-no-retry", runner=runner
            )
        self.assertEqual(result["outcome"], "completed_with_cleanup_pending")
        self.assertEqual(
            sum(argv[1:3] == ("container", "rm") for argv in docker.calls), 1
        )

    locals()[
        "test_all_stopped_predecessors_removed_before_launch_"
        "images_after_launch"
    ] = _all_stopped_predecessors
    locals()[
        "test_existing_current_image_container_is_reused_"
        "without_stop_or_removal"
    ] = _reuse_current_image
    locals()[
        "test_same_fingerprint_different_prior_image_is_replaced_"
        "before_candidate_launch"
    ] = _replace_prior_image
