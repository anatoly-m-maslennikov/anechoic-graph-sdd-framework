"""Check runtime settings through the mounted carrier and public Seed API."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from runtime_settings_CS7.runtime_settings_CS7__public import (
    CONTAINER_SETTINGS_FILENAME,
    atom_lifecycle_routing,
    read_container_settings,
    runtime_deadline,
    runtime_timeout,
)


class RuntimeTimeoutTests(unittest.TestCase):
    def test_mounted_storage_and_timeout_override(self):
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            carrier = root / CONTAINER_SETTINGS_FILENAME
            carrier.write_text(
                '[container]\nhttp_port = 8092\nworkbench_storage = "memory"\n'
                'journal_storage = "duckdb"\n[timeouts]\nwork_seconds = 12\n',
                encoding="utf-8",
            )
            settings = read_container_settings(root)
            self.assertEqual(
                (settings.workbench_storage, settings.journal_storage),
                ("memory", "duckdb"),
            )
            with patch.dict(
                os.environ,
                {"ANECHOIC_HOST_SETTINGS": str(carrier)},
                clear=True,
            ):
                self.assertEqual(runtime_timeout("work"), 12)
                self.assertIsNotNone(runtime_deadline("work"))

    def test_master_switch_disables_deadlines(self):
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            carrier = root / CONTAINER_SETTINGS_FILENAME
            carrier.write_text(
                "[container]\nhttp_port = 8092\n[timeouts]\nenabled = false\n",
                encoding="utf-8",
            )
            with patch.dict(
                os.environ,
                {"ANECHOIC_HOST_SETTINGS": str(carrier)},
                clear=True,
            ):
                self.assertIsNone(runtime_timeout("work"))
                self.assertIsNone(runtime_deadline("work"))
                with self.assertRaisesRegex(
                    ValueError, "Unknown runtime timeout"
                ):
                    runtime_timeout("typo")

    def test_release_retention_is_strict_and_defaults_independently(self):
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            carrier = root / CONTAINER_SETTINGS_FILENAME
            container = "[container]\nhttp_port = 8092\n"
            carrier.write_text(container)
            defaults = read_container_settings(root).retention
            self.assertEqual(
                (48, 30),
                (defaults.temporary_hours, defaults.release_logs_days),
            )
            carrier.write_text(
                container + "[retention]\ntemporary_hours = 24\n"
            )
            override = read_container_settings(root).retention
            self.assertEqual(
                (24, 30),
                (override.temporary_hours, override.release_logs_days),
            )
            for value in ("0", "-1", "true", "2.5", '"7"'):
                carrier.write_text(
                    container + f"[retention]\nrelease_logs_days = {value}\n"
                )
                with self.subTest(value=value), self.assertRaises(ValueError):
                    read_container_settings(root)

    def test_mounted_runtime_reads_only_the_canonical_carrier(self):
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            legacy = root / ".anechoic_runtime_config.toml"
            legacy.write_text(
                '[container]\nhttp_port = 9876\n[atom_lifecycle]\nrouting = "legacy"\n'
            )
            with patch.dict(
                os.environ,
                {
                    "ANECHOIC_MOUNTED_STARTUP": "1",
                    "ANECHOIC_PROJECTS_ROOT": str(root),
                    "ANECHOIC_HOST_SETTINGS": str(legacy),
                },
                clear=True,
            ):
                self.assertEqual("direct", atom_lifecycle_routing())
            (root / CONTAINER_SETTINGS_FILENAME).write_text(legacy.read_text())
            with patch.dict(
                os.environ,
                {
                    "ANECHOIC_MOUNTED_STARTUP": "1",
                    "ANECHOIC_PROJECTS_ROOT": str(root),
                },
                clear=True,
            ):
                self.assertEqual("legacy", atom_lifecycle_routing())

    def test_folder_only_timeout_uses_mount_even_with_a_project_argument(self):
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            project = root / "project"
            project.mkdir()
            (project / CONTAINER_SETTINGS_FILENAME).write_text(
                "[timeouts]\nwork_seconds = 12\n"
            )
            legacy = root / ".anechoic_runtime_config.toml"
            legacy.write_text("[timeouts]\nwork_seconds = 13\n")
            with patch.dict(
                os.environ,
                {
                    "ANECHOIC_MOUNTED_STARTUP": "1",
                    "ANECHOIC_HOST_SETTINGS": str(legacy),
                },
                clear=True,
            ):
                with self.assertRaisesRegex(ValueError, "root is unavailable"):
                    runtime_timeout("work", mounted_folder=project)
                os.environ["ANECHOIC_PROJECTS_ROOT"] = str(root)
                self.assertEqual(
                    120, runtime_timeout("work", mounted_folder=project)
                )
                with TemporaryDirectory() as other_folder:
                    other_mount = Path(other_folder).resolve()
                    (other_mount / CONTAINER_SETTINGS_FILENAME).write_text(
                        "[timeouts]\nwork_seconds = 14\n"
                    )
                    os.environ["ANECHOIC_PROJECTS_ROOT"] = str(other_mount)
                    self.assertEqual(
                        14, runtime_timeout("work", mounted_folder=other_mount)
                    )
