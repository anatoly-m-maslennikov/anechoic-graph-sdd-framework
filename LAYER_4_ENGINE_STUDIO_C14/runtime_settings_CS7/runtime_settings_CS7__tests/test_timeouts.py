"""Check runtime settings through the mounted carrier and public Seed API."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from runtime_settings_CS7.runtime_settings_CS7__public import (
    CONTAINER_SETTINGS_FILENAME,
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
