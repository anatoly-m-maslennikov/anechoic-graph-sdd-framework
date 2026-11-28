"""Audit the Rust lockfile from the immutable candidate image."""

import os
import subprocess
import unittest
from pathlib import Path

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS import full_suite_docker
from MCP_PATCHBAY_C21.FEATURE_MCP.docker import image_reference


class AtomIngestAuditTests(unittest.TestCase):
    def test_candidate_rust_dependencies_against_rustsec(self):
        image = os.environ["ANECHOIC_IMAGE"]
        self.assertIsNotNone(image_reference.IMMUTABLE_IMAGE.fullmatch(image))
        crate = Path(__file__).resolve().parents[2] / "atom_ingest"
        packed_crate = Path("/workspace") / crate.relative_to(Path.cwd())
        packaged_lock = subprocess.check_output(
            [
                "docker", "run", "--rm", "--pull", "never", "--network",
                "none", "--read-only", "--entrypoint", "/bin/cat", image,
                str(packed_crate / "Cargo.lock"),
            ],
            timeout=full_suite_docker.image_timeout(30),
        )
        subprocess.run(
            ["sh", str(crate / "audit/check.sh")],
            input=packaged_lock,
            check=True,
            timeout=full_suite_docker.image_timeout(180),
        )
