"""Failed-start evidence is durable before container removal."""

import json
from unittest.mock import patch

from LAYER_1_BUILD_IMAGE_C81.release_assets import LocalReleaseError

from ._container_fixture import ContainerFixture

_PRODUCER = (
    "LAYER_1_BUILD_IMAGE_C81.image_container.image_container__shared."
    "_note_failed_start"
)
_METADATA = "LAYER_1_BUILD_IMAGE_C81.release_logs.write_release_log_metadata"


class FailedStartArchiveTests(ContainerFixture):
    def setUp(self):
        super().setUp()
        self.stop_candidate()
        self.row["Config"]["Env"] = ["TOKEN=synthetic-secret"]
        self.logs = "timestamped output"
        self.archive = (
            self.root / ".anechoic_runtime/logs/local_release/startup"
        )

    def test_probe_snapshot_is_durable_before_removal(self):
        probes = [
            {
                "Start": "2026-01-01T00:00:00Z",
                "End": "2026-01-01T00:00:01Z",
                "ExitCode": 1,
                "Output": "HTTP readiness failed",
            }
        ]
        snapshot = {
            "state": {"environment": "synthetic-secret"},
            "health_probes": probes,
            "labels": {"token": "synthetic-secret"},
        }

        def observe_removal(argv, root):
            if argv[1:3] == ("container", "rm"):
                receipt = next(self.archive.glob("*.log.json"))
                self.assertEqual(
                    probes, json.loads(receipt.read_text())["health_probes"]
                )
                self.assertNotIn("synthetic-secret", receipt.read_text())
                self.assertIn(
                    "timestamped output",
                    next(self.archive.glob("*.log")).read_text(),
                )
            return self.run_docker(argv, root)

        with patch(_PRODUCER, return_value=snapshot):
            with self.assertRaises(LocalReleaseError):
                from LAYER_1_BUILD_IMAGE_C81.release_container import (
                    start_container,
                )

                start_container(
                    self.root,
                    self.selection,
                    self.image,
                    self.fingerprint,
                    18092,
                    observe_removal,
                )
        self.assertEqual(
            ("docker", "container", "rm", self.identifier), self.calls[-1]
        )

    def test_no_probe_keeps_original_archive_metadata(self):
        with patch(_PRODUCER, return_value={"state": {"exit_code": 137}}):
            with self.assertRaises(LocalReleaseError):
                self.start()
        metadata = json.loads(
            next(self.archive.glob("*.log.json")).read_text()
        )
        self.assertNotIn("health_probes", metadata)
        self.assertEqual(
            ("docker", "container", "rm", self.identifier), self.calls[-1]
        )

    def test_failed_metadata_write_preserves_container_and_transcript(self):
        with (
            patch(_PRODUCER, return_value={"health_probes": []}),
            patch(_METADATA, side_effect=OSError("write failed")),
        ):
            with self.assertRaises(LocalReleaseError) as raised:
                self.start()
        self.assertTrue(list(self.archive.glob("*.log")))
        self.assertFalse(list(self.archive.glob("*.log.json")))
        self.assertFalse(
            any(call[1:3] == ("container", "rm") for call in self.calls)
        )
        self.assertTrue(
            any(
                "retained after log export" in note
                for note in raised.exception.__notes__
            )
        )

    def test_failed_log_export_preserves_container_and_image(self):
        import subprocess
        from LAYER_1_BUILD_IMAGE_C81.release_container import start_container

        def fail_export(argv, root):
            if argv[1:3] == ("container", "logs"):
                self.calls.append(argv)
                return subprocess.CompletedProcess(argv, 1, "", "failed")
            return self.run_docker(argv, root)

        with patch(_PRODUCER, return_value={"health_probes": []}):
            with self.assertRaises(LocalReleaseError):
                start_container(
                    self.root,
                    self.selection,
                    self.image,
                    self.fingerprint,
                    18092,
                    fail_export,
                )
        self.assertFalse(
            any(call[1:3] == ("container", "rm") for call in self.calls)
        )
        self.assertFalse(
            any(call[1:3] == ("image", "rm") for call in self.calls)
        )

    def test_joint_producer_sanitizes_probe_in_note_and_archive(self):
        snapshot = self.diagnostic_row()
        snapshot["environment"] = "synthetic-secret"
        snapshot["health_probes"] = [
            {
                "Start": "2026-01-01T00:00:00Z",
                "End": "2026-01-01T00:00:01Z",
                "ExitCode": 1,
                "Output": "Health check exceeded timeout (30s): ANECHOIC_HEALTH_MCP_INITIALIZE_STARTED\nTOKEN=synthetic-secret\n",
            }
        ]
        with patch.object(self, "diagnostic_row", return_value=snapshot):
            with self.assertRaises(LocalReleaseError) as raised:
                self.start()
        note = raised.exception.__notes__[-1]
        archive = next(self.archive.glob("*.log.json")).read_text()
        self.assertNotIn("synthetic-secret", note)
        self.assertNotIn("synthetic-secret", archive)
        self.assertIn("Health check exceeded timeout (30s)", note)
        self.assertIn("ANECHOIC_HEALTH_MCP_INITIALIZE_STARTED", note)
        self.assertIn("Health check exceeded timeout (30s)", archive)
        self.assertIn("ANECHOIC_HEALTH_MCP_INITIALIZE_STARTED", archive)
        self.assertIs(json.loads(archive)["health_probes"][0]["output_omitted"], True)
        self.assertEqual(
            json.loads(note.split(": ", 1)[1])["health_probes"],
            json.loads(archive)["health_probes"],
        )

    def test_joint_unverified_container_has_no_archive_or_removal(self):
        self.row["Config"]["Labels"]["org.anechoic.project"] = "e" * 64
        with self.assertRaises(LocalReleaseError):
            self.start()
        self.assertFalse(self.archive.exists())
        self.assertFalse(
            any(c[1:3] == ("container", "rm") for c in self.calls)
        )

    def test_joint_no_probe_writes_archive_without_probe_field(self):
        with self.assertRaises(LocalReleaseError):
            self.start()
        metadata = json.loads(
            next(self.archive.glob("*.log.json")).read_text()
        )
        self.assertNotIn("health_probes", metadata)
        self.assertEqual(
            ("docker", "container", "rm", self.identifier), self.calls[-1]
        )
