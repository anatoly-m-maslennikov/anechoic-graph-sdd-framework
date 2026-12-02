"""Verify candidate image ordering around release replacement."""

import unittest

from LAYER_2_LOCAL_RELEASE_C63.LAYER_2_LOCAL_RELEASE_C63__shared import (
    run_local_release,
)


def image_order_case(
    self,
):
    events = []

    self.image.resolve.side_effect = lambda **kw: self._resolve_image(
        events, **kw
    )
    runner, _ = self._runner()

    def start(root, selection, image, fingerprint, port, runner, **kwargs):
        events.append("launch")
        self.assertEqual(
            (self.root, self.image_id, "b" * 64, 12345),
            (root, image, fingerprint, port),
        )
        return "http://localhost:12345/mcp"

    self.start_container.side_effect = start
    result = run_local_release(
        self.root,
        run_id="image-order",
        runner=lambda argv, cwd: self._record_gate(runner, events, argv, cwd),
    )
    self.assertEqual("completed", result["outcome"], result)
    self._assert_candidate_image_order(events, result)


class ImageOrderCases:
    def _assert_candidate_image_order(self, events, result):
        prepared, rechecked, installed = self.image_factory.call_args_list
        self.assertEqual(prepared, rechecked)
        self.assertEqual({"project_root": self.root}, installed.kwargs)
        self.assertEqual(
            [unittest.mock.call(use_packaged_assets=True)] * 4,
            self.image.identity.call_args_list,
        )
        source, temporary = prepared.args
        self.assertTrue(
            source.is_relative_to(
                self.root / ".anechoic_tmp/simple_local_release"
            )
        )
        self.assertEqual(source.parent / "image_builds", temporary)
        self.assertEqual(
            self.runtime / "simple_local_release/package", installed.args[0]
        )
        self._assert_phase_order(events)
        self.assertEqual(
            "http://127.0.0.1:49152/anechoic/mcp", result["canary_endpoint"]
        )

    def _assert_phase_order(self, events):
        self.assertLess(
            events.index("preflight-green"), events.index("static-green")
        )
        self.assertLess(
            events.index("static-green"), events.index("functional-green")
        )
        self.assertLess(
            events.index("functional-green"), events.index("candidate-resolve")
        )
        self.assertLess(
            events.index("candidate-resolve"),
            events.index("image-tests-green"),
        )
        self.assertLess(
            events.index("image-tests-green"), events.index("canary-green")
        )
        self.assertLess(
            events.index("canary-green"), events.index("candidate-recheck")
        )
        self.assertLess(
            events.index("candidate-recheck"),
            events.index("installed-resolve"),
        )
        self.assertLess(
            events.index("installed-resolve"), events.index("launch")
        )
        self.assertLess(
            events.index("launch"), events.index("post-smoke-image-cleanup")
        )

    def _resolve_image(self, events, **kwargs):
        if kwargs == {"use_packaged_assets": True}:
            events.append("candidate-resolve")
            self.assertEqual(
                "obsolete", (self.installed / "old.txt").read_text()
            )
            self.assertFalse(
                (self.runtime / "simple_local_release/package").exists()
            )
            self.assertFalse((self.root / ".agents/skills/ane").exists())
        else:
            self.assertEqual(
                {"explicit_id": self.image_id, "build_if_missing": False},
                kwargs,
            )
            if (self.runtime / "simple_local_release/package").is_dir():
                events.append("installed-resolve")
            else:
                events.append("candidate-recheck")
                self.assertEqual(
                    "obsolete", (self.installed / "old.txt").read_text()
                )
        return self.image_id

    def _record_gate(self, runner, events, argv, cwd):
        result = runner(argv, cwd)
        if "--phase" in argv:
            phase = argv[argv.index("--phase") + 1]
            bump = "0.4.1" if phase == "preflight" else "0.4.1.1"
            self.assertIn(
                f'version = "{bump}"',
                (self.root / "version.toml").read_text(),
            )
            if phase in {"image-tests", "canary"}:
                self.assertEqual(
                    "obsolete", (self.installed / "old.txt").read_text()
                )
                self.assertEqual(
                    self.image_id,
                    argv[argv.index("--candidate-image") + 1],
                )
            if phase == "canary":
                self.assertEqual(
                    "image-order", argv[argv.index("--run-id") + 1]
                )
            events.append(f"{phase}-green")
        elif argv[:3] == ("docker", "image", "ls"):
            events.append("post-smoke-image-cleanup")
        return result


image_order_case.__name__ = (
    "test_image_is_verified_before_replacement_and_installed_"
    "launch_cannot_build"
)
setattr(ImageOrderCases, image_order_case.__name__, image_order_case)
