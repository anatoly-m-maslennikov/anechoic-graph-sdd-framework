"""Verify saved container settings at the host launcher boundary."""

import json
import os
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.docker__shared import (
    SharedMcpLauncher,
)


class MountedSharedContainerSettingsTests(unittest.TestCase):
    def setUp(self):
        temporary = self.enterContext(TemporaryDirectory())
        self.root = Path(temporary).resolve()
        self.mount = self.root / "mounted"
        self.mount.mkdir()
        self.carrier = self.mount / ".anechoic_global_runtime_settings.toml"
        self.image = "sha256:" + "a" * 64

    def test_saved_values_reach_the_start_command(self):
        self.carrier.write_text(
            "schema_version = 1\n[container]\nhttp_port = 7777\n"
            f'image = "{self.image}"\n'
            'docker_context = "configured-context"\nmode = "projects"\n'
            "startup_timeout_seconds = 120\nreadiness_timeout_seconds = 240\n"
            'workbench_storage = "memory"\njournal_storage = "duckdb"\n'
        )
        with patch.dict(
            os.environ, {"DOCKER_HOST": "unix:///tmp/ignored.sock"}
        ):
            plan = SharedMcpLauncher().prepare(mounted_folder=self.mount)
        self.assertEqual(plan["image"], self.image)
        self.assertEqual(plan["http_port"], 7777)
        self.assertEqual(
            plan["environment"]["DOCKER_CONTEXT"], "configured-context"
        )
        self.assertNotIn("DOCKER_HOST", plan["environment"])
        self.assertEqual(["up", "-d", "shared-mcp"], plan["command"][-3:])

    def test_invalid_mounted_settings_do_not_fall_back_to_legacy_parameters(
        self,
    ):
        legacy = self.root / "runtime.toml"
        legacy.write_text(
            "schema_version = 1\n[shared_mcp]\n"
            f'project_root = "{self.mount}"\nhttp_port = 8092\n'
        )
        launcher = SharedMcpLauncher()
        self.assertEqual(
            launcher.prepare(legacy, self.image)["http_port"], 8092
        )
        self.carrier.write_text("[container]\nhttp_port = false\n")
        with self.assertRaisesRegex(ValueError, "^invalid_host_settings$"):
            launcher.prepare(legacy, self.image)

    def test_missing_settings_uses_selected_image_port_without_a_file_bind(
        self,
    ):
        legacy = self.mount / ".anechoic_runtime_config.toml"
        legacy.write_text("[container]\nhttp_port = false\n")
        runner = self._image_inspection()
        with patch.dict(os.environ, {}, clear=True):
            plan = SharedMcpLauncher(runner=runner).prepare(
                mounted_folder=self.mount
            )
        self.assertEqual(
            "anechoic-runtime:local", runner.call_args.args[0][-1]
        )
        self.assertEqual(self.image, plan["image"])
        self.assertEqual(17443, plan["http_port"])
        self.assertEqual(
            "17443", plan["environment"]["ANECHOIC_MCP_HTTP_PORT"]
        )
        self.assertEqual("1", plan["environment"]["ANECHOIC_MOUNTED_STARTUP"])
        self.assertEqual("", plan["environment"]["ANECHOIC_HOST_SETTINGS"])
        self.assertEqual(1, plan["command"].count("-f"))
        self.assertFalse(self.carrier.exists())

    def test_folder_only_rejects_single_project_before_docker(self):
        self.carrier.write_text('[container]\nmode = "project"\n')
        runner = Mock()
        with self.assertRaisesRegex(ValueError, "^invalid_host_settings$"):
            SharedMcpLauncher(runner=runner).prepare(mounted_folder=self.mount)
        runner.assert_not_called()

    def test_selected_immutable_image_precedes_the_development_alias(self):
        runner = self._image_inspection()
        with patch.dict(os.environ, {"ANECHOIC_SELECTED_IMAGE": self.image}):
            plan = SharedMcpLauncher(runner=runner).prepare(
                mounted_folder=self.mount
            )
        self.assertEqual(self.image, runner.call_args.args[0][-1])
        self.assertEqual(self.image, plan["environment"]["ANECHOIC_IMAGE"])

    def test_explicit_and_mounted_images_precede_delivery_selection(self):
        runner = Mock()
        explicit = "sha256:" + "b" * 64
        delivery = "sha256:" + "c" * 64
        self.carrier.write_text(
            f'[container]\nhttp_port = 18092\nimage = "{self.image}"\n'
        )
        launcher = SharedMcpLauncher(runner=runner)
        with patch.dict(os.environ, {"ANECHOIC_SELECTED_IMAGE": delivery}):
            plan = launcher.prepare(mounted_folder=self.mount)
            override = launcher.prepare(
                mounted_folder=self.mount, image=explicit
            )
        self.assertEqual(self.image, plan["image"])
        self.assertEqual(explicit, override["image"])
        runner.assert_not_called()

    def test_invalid_present_settings_refuse_before_image_inspection(self):
        self.carrier.write_text("[container]\nhttp_port = false\n")
        runner = Mock()
        with self.assertRaisesRegex(ValueError, "^invalid_host_settings$"):
            SharedMcpLauncher(runner=runner).prepare(mounted_folder=self.mount)
        runner.assert_not_called()

    def test_retention_only_file_inherits_selected_image_port(self):
        self.carrier.write_text("[retention]\ntemporary_hours = 7\n")
        runner = self._image_inspection()
        plan = SharedMcpLauncher(runner=runner).prepare(
            mounted_folder=self.mount, image="anechoic-runtime:chosen"
        )
        self.assertEqual(
            "anechoic-runtime:chosen", runner.call_args.args[0][-1]
        )
        self.assertEqual(self.image, plan["environment"]["ANECHOIC_IMAGE"])
        self.assertEqual(17443, plan["http_port"])

    def test_configured_tag_is_pinned_even_with_an_explicit_port(self):
        self.carrier.write_text(
            '[container]\nhttp_port = 18092\nimage = "anechoic-runtime:chosen"\n'
        )
        runner = self._image_inspection()
        plan = SharedMcpLauncher(runner=runner).prepare(
            mounted_folder=self.mount
        )
        self.assertEqual(
            "anechoic-runtime:chosen", runner.call_args.args[0][-1]
        )
        self.assertEqual(self.image, plan["environment"]["ANECHOIC_IMAGE"])
        self.assertEqual(18092, plan["http_port"])

    def _image_inspection(self):
        return Mock(
            return_value=CompletedProcess(
                [],
                0,
                stdout=json.dumps(
                    {
                        "Id": self.image,
                        "Config": {
                            "Labels": {
                                "org.anechoic.shared-http-port": "17443"
                            }
                        },
                    }
                ),
            )
        )
