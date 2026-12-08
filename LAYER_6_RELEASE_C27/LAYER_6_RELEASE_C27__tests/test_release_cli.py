"""Host release dispatch and refusals, with release effects replaced."""

from __future__ import annotations

from contextlib import redirect_stdout
import io
import json
import os
import runpy
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import ANY, patch

from LAYER_6_RELEASE_C27__tests.LAYER_6_RELEASE_C27__tests__shared import (
    DRAFT,
    ReleaseCliFixture,
)

REPOSITORY = Path(__file__).resolve().parents[2]
LOCAL = "LAYER_2_LOCAL_RELEASE_C63.LAYER_2_LOCAL_RELEASE_C63__shared"
LOCAL_ENTRY = LOCAL + ".run_local_release"
CANDIDATE = Path("/private/candidate")
REVISION = "1" * 40
PUBLIC_MODULE = "LAYER_3_PUBLIC_RELEASE_C64.LAYER_3_PUBLIC_RELEASE_C64__shared"
PUBLIC_ENTRY = PUBLIC_MODULE + ".run_public_release"
IMAGE_ENTRY = "LAYER_1_BUILD_IMAGE_C81.LAYER_1_BUILD_IMAGE_C81__shared"


class ReleaseCliTests(ReleaseCliFixture, unittest.TestCase):
    def test_shell_entries_use_release_dispatcher(self) -> None:
        release = REPOSITORY / "LAYER_6_RELEASE_C27"
        with tempfile.TemporaryDirectory() as directory:
            uv = Path(directory) / "uv"
            uv.write_text("#!/bin/sh\nprintf '%s\\n' \"$@\"\n")
            uv.chmod(0o700)
            env = os.environ | {
                "PATH": directory + os.pathsep + os.environ.get("PATH", "")
            }
            for launcher, operation in (
                ("LAYER_2_LOCAL_RELEASE_C63/release_local", "local"),
                ("LAYER_3_PUBLIC_RELEASE_C64/release_public", "public"),
                ("LAYER_1_BUILD_IMAGE_C81/build_image", "build-image"),
            ):
                with self.subTest(launcher=launcher):
                    arguments = subprocess.check_output(
                        [release / launcher, "--help"],
                        cwd=directory,
                        env=env,
                        text=True,
                    ).splitlines()
                    self.assertEqual(
                        [str(release / "release.py"), operation, "--help"],
                        arguments[-3:],
                    )

    def test_build_image_dispatch(self) -> None:
        result = {"outcome": "completed", "image_id": "sha256:" + "a" * 64}
        entry = IMAGE_ENTRY + ".build_image"
        with patch(entry, return_value=result) as build:
            self.assertEqual(
                self.invoke(["build-image", "--run-id", "build-1"]),
                (0, result),
            )
        build.assert_called_once_with(REPOSITORY, run_id="build-1")

    def test_default_local_result_links_full_log(self):
        result = {
            "outcome": "completed",
            "receipt_path": "receipt.md",
            "evidence": {
                "accepted_source_sha": REVISION,
                "image_build_sha": "2" * 40,
                "image_id": "sha256:" + "a" * 64,
                "test_gates": ["static tests"],
                "verified_phases": {"static tests": {"source_sha": REVISION}},
            },
        }

        def run(*args, **kwargs):
            print("completed the gate")
            return result

        args = ["local", "--run-id", "test", "--status"]
        with patch(LOCAL_ENTRY, side_effect=run):
            code, summary = self.invoke(args)
        log = Path(summary["log"])
        self.assertEqual(0, code)
        self.assertEqual("test", summary["run_id"])
        self.assertEqual("receipt.md", summary["receipt_path"])
        self.assertEqual(REVISION, summary["source_revision"])
        self.assertEqual(result["evidence"]["image_id"], summary["image_id"])
        self.assertEqual({"static tests": "verified"}, summary["gates"])
        self.assertNotIn("evidence", summary)
        progress, receipt = log.read_text().splitlines()
        self.assertEqual("completed the gate", progress)
        self.assertEqual(result, json.loads(receipt))

    def test_run_image_dispatch(self) -> None:
        image = "sha256:" + "a" * 64
        result = {"ready": True, "image": image}
        with patch(
            IMAGE_ENTRY + ".launch_shared_image", return_value=result
        ) as launch:
            arguments = [
                "run-image",
                "--image",
                image,
                "--host-settings",
                "runtime.toml",
                "--apply",
                "--verify-mcp",
            ]
            self.assertEqual(
                self.invoke(arguments), (0, {**result, "outcome": "completed"})
            )
        launch.assert_called_once_with(
            host_settings=Path("runtime.toml"),
            image=image,
            apply=True,
            verify_mcp=True,
            startup_timeout=None,
            readiness_timeout=None,
        )

    def test_run_image_uses_saved_mounted_settings(self) -> None:
        result = {"mode": "dry-run", "http_port": 7777}
        with patch(
            IMAGE_ENTRY + ".launch_shared_image", return_value=result
        ) as launch:
            self.assertEqual(
                self.invoke(["run-image", "--mounted-folder", "/mounted"]),
                (0, {**result, "outcome": "completed"}),
            )
        launch.assert_called_once_with(
            host_settings=None,
            image=None,
            mounted_folder=Path("/mounted"),
            apply=False,
            verify_mcp=False,
            startup_timeout=None,
            readiness_timeout=None,
        )

    def _prepared_source(self):
        return patch(
            LOCAL + ".prepare_local",
            return_value={
                "project_root": str(CANDIDATE),
                "revision": REVISION,
            },
        )

    def test_local_resume_dispatch_preserves_run_id_and_saved_options(
        self,
    ) -> None:
        result = {"outcome": "completed", "receipt_path": "receipt.json"}
        state = {
            "outcome": "completed",
            "run_id": "local-1",
            "source_root": None,
            "docker_context": None,
        }
        with patch(LOCAL_ENTRY, side_effect=[state, result]) as run:
            self.assertEqual(
                self.invoke(["local", "--verbose", "--resume", "--run-id", "local-1"]),
                (
                    0,
                    result
                    | {"run_id": "local-1", "project_root": str(REPOSITORY)},
                ),
            )
        self.assertEqual(2, run.call_count)
        self.assertEqual((REPOSITORY,), run.call_args.args)
        self.assertEqual("local-1", run.call_args.kwargs["run_id"])
        self.assertIs(run.call_args.kwargs["resume"], True)
        self.assertIsNone(run.call_args.kwargs.get("image_mode"))
        self.assertIsNone(run.call_args.kwargs.get("test_modules"))

    def test_local_cli_can_run_without_public_component(self) -> None:
        result = {"outcome": "completed"}
        with (
            self._prepared_source(),
            patch(LOCAL + ".run_snapshot_release", return_value=result),
            patch.dict(
                sys.modules,
                {PUBLIC_MODULE: None},
            ),
            redirect_stdout(io.StringIO()) as output,
        ):
            command = runpy.run_path(
                str(
                    REPOSITORY / "LAYER_6_RELEASE_C27/release.py"
                )
            )
            self.assertEqual(0, command["main"](["local", "--verbose"]))
        payload = json.loads(output.getvalue())
        self.assertEqual(payload["outcome"], "completed")
        self.assertEqual(payload["target_root"], str(REPOSITORY))

    def test_local_dispatch_forwards_repeatable_focused_modules(self) -> None:
        result = {"outcome": "completed", "receipt_path": "receipt.json"}
        modules = (
            (
                "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJEC"
                "T_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_first.py"
            ),
            "LAYER_4_ENGINE_STUDIO_C14/component/tests/test_second.py",
        )
        with (
            self._prepared_source(),
            patch(LOCAL + ".run_snapshot_release", return_value=result) as run,
        ):
            self.assertEqual(
                self.invoke(
                    [
                        "local",
                        "--verbose",
                        "--run-id",
                        "local-focused",
                        "--image-mode",
                        "existing",
                        "--test-module",
                        modules[0],
                        "--test-module",
                        modules[1],
                    ]
                ),
                (
                    0,
                    result
                    | {
                        "run_id": "local-focused",
                        "project_root": str(REPOSITORY),
                        "target_root": str(REPOSITORY),
                        "source_root": str(CANDIDATE),
                        "source_revision": REVISION,
                    },
                ),
            )
        run.assert_called_once_with(
            CANDIDATE,
            target_root=REPOSITORY,
            source_revision=REVISION,
            run_id="local-focused",
            image_mode="existing",
            test_modules=modules,
            started_at=ANY,
        )

    def test_public_dispatch_without_runtime_settings(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            draft = Path(directory) / "draft.json"
            draft.write_text(json.dumps(DRAFT), encoding="utf-8")
            result = {
                "outcome": "completed",
                "version_history_entry": "## 1.0.1",
            }
            with patch(PUBLIC_ENTRY, return_value=result) as run:
                status, actual = self.invoke(
                    [
                        "public",
                        "--run-id",
                        "public-1",
                        "--project-root",
                        directory,
                        "--base",
                        "main",
                        "--head",
                        "candidate",
                        "--content-draft",
                        str(draft),
                    ]
                )
            self.assertEqual((status, actual), (0, result))
            run.assert_called_once_with(
                Path(directory).resolve(),
                run_id="public-1",
                base_ref="main",
                head_ref="candidate",
                content_draft=DRAFT,
            )

    def test_missing_draft_requests_evidence(self) -> None:
        result = {"outcome": "input_required", "completed_tickets": []}
        with patch(PUBLIC_ENTRY, return_value=result) as run:
            self.assertEqual(
                self.invoke(["public", "--run-id", "public-1"]), (1, result)
            )
        run.assert_called_once_with(
            REPOSITORY,
            run_id="public-1",
            base_ref="origin/main",
            head_ref="amm/dev",
            content_draft=None,
        )
