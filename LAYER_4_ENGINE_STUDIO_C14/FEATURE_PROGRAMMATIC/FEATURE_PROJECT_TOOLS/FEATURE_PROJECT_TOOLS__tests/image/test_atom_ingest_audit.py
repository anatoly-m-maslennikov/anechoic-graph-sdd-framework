"""Audit the Rust lockfiles from the immutable candidate image."""

import os
import re
import subprocess
import unittest
from pathlib import Path

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.release_image.release_image__shared import (
    image_timeout,
)


class AtomIngestAuditTests(unittest.TestCase):
    def test_candidate_rust_dependencies_against_rustsec(self):
        image = os.environ["ANECHOIC_IMAGE"]
        self.assertIsNotNone(re.fullmatch(r"sha256:[0-9a-f]{64}", image))
        programmatic = Path(__file__).resolve().parents[3]
        crate = programmatic / "FEATURE_TOOLS/ADAPTERS_C30/atom_ingest"
        graph = programmatic / (
            "IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/"
            "source_capture_rust"
        )
        for source in (crate, graph):
            with self.subTest(crate=source.name):
                self._audit(image, source, crate / "audit/audit__shared.sh")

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
