"""Audit the Rust lockfiles from the immutable candidate image."""

import os
import subprocess
import unittest
from pathlib import Path

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.release_image.release_image__shared import (
    image_timeout,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.image import (
    image_reference,
)


class AtomIngestAuditTests(unittest.TestCase):
    def test_candidate_rust_dependencies_against_rustsec(self):
        image = os.environ["ANECHOIC_IMAGE"]
        self.assertIsNotNone(image_reference.IMMUTABLE_IMAGE.fullmatch(image))
        crate = Path(__file__).resolve().parents[2] / "atom_ingest"
        graph = crate.parents[3] / (
            "FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61"
            "/source_capture_rust"
        )
        for source in (crate, graph):
            with self.subTest(crate=source.name):
                self._audit(image, source, crate / "audit/check.sh")

    def _audit(self, image, crate, script):
        packed_crate = Path("/workspace") / crate.relative_to(Path.cwd())
        packaged_lock = subprocess.check_output(
            [
                "docker",
                "run",
                "--rm",
                "--pull",
                "never",
                "--network",
                "none",
                "--read-only",
                "--entrypoint",
                "/bin/cat",
                image,
                str(packed_crate / "Cargo.lock"),
            ],
            timeout=image_timeout(30),
        )
        subprocess.run(
            ["sh", str(script)],
            input=packaged_lock,
            check=True,
            timeout=image_timeout(180),
        )
