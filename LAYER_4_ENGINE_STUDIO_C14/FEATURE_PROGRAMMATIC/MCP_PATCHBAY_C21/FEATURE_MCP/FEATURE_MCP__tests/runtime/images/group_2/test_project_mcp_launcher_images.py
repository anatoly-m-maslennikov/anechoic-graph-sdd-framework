"""Golden contract for Project MCP image identity and admission."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch


from ..group_5.launcher_images_test_support import ImageFixture

APP = Path(__file__).resolve().parents[4]
DOCKER = APP / "docker"

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.image_runtime.image_runtime__shared import (  # noqa: E402
    DOCKERIGNORE,
    RETIRED_ASSETS,
)  # noqa: E402
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.image.image__shared import (  # noqa: E402
    TOOL_REGISTRY,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.image_runtime.image_runtime__shared import (  # noqa: E402
    ImageError,
)  # noqa: E402
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.docker__shared import (  # noqa: E402
    ImageManager,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.project.backend.backend__shared import (  # noqa: E402
    ProjectMcpBackend,
)  # noqa: E402


IMAGE_ID = "sha256:" + "a" * 64
FRAMEWORK_VERSION = "0.4.4.9"


class ImageGoldenTests(ImageFixture, unittest.TestCase):
    def test_identity_is_source_bound_but_independent_of_project_context(
        self,
    ) -> None:
        source = APP.parents[2]

        def no_docker(*_args, **_kwargs):
            return self.fail("identity must not invoke Docker")

        before = self.manager(source, no_docker).identity()

        project_state = self.fixture_root / "project" / ".anechoic_demo"
        project_state.mkdir(parents=True)
        (project_state / "anechoic_project_settings.toml").write_text(
            "changed", encoding="utf-8"
        )
        (project_state / "generated-output.json").write_text(
            "changed", encoding="utf-8"
        )
        other_project = project_state.parent
        after = ImageManager(
            source,
            executor=no_docker,
            timeout=7,
            uid=1000,
            gid=1000,
            platform="linux/amd64",
            project_root=other_project,
        ).identity()

        self._assert_manifest_context(source, before, no_docker)
        self.assertEqual(before.fingerprint, after.fingerprint)
        self.assertEqual("linux/amd64", before.platform)

    def _assert_manifest_context(self, source, identity, executor):
        self.assertTrue(identity.manifest)
        paths = {row.path for row in identity.manifest}
        self.assertIn(
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/server.py",
            paths,
        )
        docker = "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/"
        self.assertIn(docker + "docker__shared.py", paths)
        self.assertNotIn(docker + "runtime_images.py", paths)
        self.assertIn(
            (
                "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/"
                "FEATURE_IWE_CONSOLE_FRONTEND/package.json"
            ),
            paths,
        )
        context = self.fixture_root / "real-context"
        context.mkdir()
        self.manager(source, executor)._assemble(context, identity)
        for relative in (
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/server.py",
            (
                "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/"
                "FEATURE_IWE_CONSOLE_FRONTEND/package.json"
            ),
        ):
            self.assertTrue((context / relative).is_file())

    def _image_inspection(self, identity):
        def executor(argv, **_kwargs):
            if "ls" in argv:
                return subprocess.CompletedProcess(
                    argv, 0, IMAGE_ID + "\n", ""
                )
            return subprocess.CompletedProcess(
                argv,
                0,
                json.dumps(
                    [
                        {
                            "Id": IMAGE_ID,
                            "Created": "2026-10-21T14:15:16Z",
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
                ),
                "",
            )

        return executor

    def test_retired_assets_stay_out_of_context_and_fingerprint(self) -> None:
        source = self.source_fixture()
        manager = self.manager(
            source, lambda *_a, **_k: self.fail("Docker is not needed")
        )
        before = manager.identity()
        for relative in RETIRED_ASSETS:
            path = source / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("{}")
        self.assertEqual(before, manager.identity())
        context = self.fixture_root / "context"
        context.mkdir()
        manager._assemble(context, before)
        self.assertEqual(
            before.tool_registry, (context / TOOL_REGISTRY).read_bytes()
        )
        self.assertTrue(
            all(not (context / path).exists() for path in RETIRED_ASSETS)
        )
        with patch.object(
            ImageManager, "_refresh_model", return_value="b" * 64
        ):
            self.assertEqual(
                before.fingerprint, manager.identity().fingerprint
            )
            with self.assertRaises(ImageError):
                manager._current(before)

    def test_context_removes_empty_directories_and_regular_finder_metadata(
        self,
    ) -> None:
        source = self.source_fixture()
        (source / DOCKERIGNORE).write_text(".git\n")
        manager = self.manager(
            source, lambda *_a, **_k: self.fail("Docker is not needed")
        )
        identity = manager.identity()
        context = self.fixture_root / "context"
        context.mkdir()
        manager._assemble(context, identity)
        metadata = context / ".DS_Store"
        metadata.touch()
        (context / "empty/nested").mkdir(parents=True)
        (context / "metadata-only/nested").mkdir(parents=True)
        (context / "metadata-only/nested/.DS_Store").touch()
        manager._verify_context(context, identity)
        self.assertFalse(metadata.exists())
        self.assertFalse((context / "empty").exists())
        self.assertFalse((context / "metadata-only").exists())
        metadata.symlink_to(context / "version.toml")
        with self.assertRaises(ImageError):
            manager._verify_context(context, identity)

    def test_visible_control_root_is_excluded_from_image_context(self) -> None:
        source = self.source_fixture()
        manager = self.manager(
            source, lambda *_a, **_k: self.fail("Docker is not needed")
        )
        before = manager.identity()
        control = source / "_anechoic_other"
        control.mkdir()
        (control / "private.py").write_text("secret")
        self.assertEqual(before.fingerprint, manager.identity().fingerprint)
        self.assertNotIn(
            "_anechoic_other/private.py",
            [item.path for item in manager.identity().manifest],
        )

    def test_admitted_source_change_changes_fingerprint(self) -> None:
        source = self.source_fixture()

        def no_docker(*_args, **_kwargs):
            return self.fail("identity must not invoke Docker")

        before = self.manager(source, no_docker).identity()
        server = source / (
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/server.py"
        )
        server.write_text("SERVER = 'two'\n", encoding="utf-8")
        after = self.manager(source, no_docker).identity()
        self.assertNotEqual(before.fingerprint, after.fingerprint)

    def test_test_package_stays_outside_image_identity(self) -> None:
        source = self.source_fixture()
        manager = self.manager(
            source, lambda *_a, **_k: self.fail("Docker is not needed")
        )
        before = manager.identity(use_packaged_assets=True)
        suite = source / APP.relative_to(APP.parents[2]) / "FEATURE_MCP__tests"
        assets = suite / "assets"
        assets.mkdir(parents=True)
        (suite / "test_server.py").write_text("pass\n", encoding="utf-8")
        (assets / "input.json").write_text("{}", encoding="utf-8")
        self.assertEqual(before, manager.identity(use_packaged_assets=True))

    def test_backend_refuses_checkout_changed_after_image_resolution(
        self,
    ) -> None:
        source = self.source_fixture()
        identity = self.manager(source, lambda *_a, **_k: None).identity(
            use_packaged_assets=True
        )
        manager = self.manager(source, self._image_inspection(identity))
        resolve = manager.resolve

        def resolve_then_change(**kwargs):
            image = resolve(**kwargs)
            (
                source
                / (
                    "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/"
                    "server.py"
                )
            ).write_text("changed")
            return image

        with (
            patch(
                (
                    "FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.docker__shared."
                    "ImageManager"
                ),
                return_value=manager,
            ),
            patch.object(
                ProjectMcpBackend, "_native_package", return_value=object()
            ),
            patch.object(manager, "resolve", side_effect=resolve_then_change),
        ):
            with self.assertRaises(ImageError) as refused:
                ProjectMcpBackend(build_if_missing=False).resolve_image(
                    source, None, project_root=APP.parents[2]
                )
        self.assertEqual("IMAGE_REFUSED", refused.exception.code)

    def test_missing_or_changed_required_source_input_is_attributable(
        self,
    ) -> None:
        missing_source = self.fixture_root / "missing-source"
        missing_source.mkdir()
        with self.assertRaises(ImageError) as raised:
            self.manager(missing_source, lambda *_a, **_k: None).identity()
        self.assertEqual("IMAGE_INPUT_UNAVAILABLE", raised.exception.code)
