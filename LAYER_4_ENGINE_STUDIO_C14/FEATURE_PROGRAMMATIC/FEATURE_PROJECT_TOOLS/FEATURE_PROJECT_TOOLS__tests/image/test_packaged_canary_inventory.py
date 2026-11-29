"""Keep the inventory smoke tied to the packaged Project database."""

from hashlib import sha256
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import yaml

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.test_suite__shared import (
    _release_canary as canary,
)


class PackagedCanaryInventoryTests(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("ANECHOIC_IMAGE"), "candidate image required"
    )
    def test_carrier_issue_is_accounted_for_and_missing_carrier_blocks_smoke(
        self,
    ):
        fixture, package, selection = self._project()
        probe = canary._mcp_ready
        observed = []

        def check_inventory(port, timeout, **options):
            status = probe(port, timeout, **options)
            if status != "ready":
                return status
            observed.append(status)
            prefix, count, digest = options["inventory"]
            options["inventory"] = prefix, count + 1, digest
            return probe(port, timeout, **options)

        with (
            patch.object(canary, "_mcp_ready", side_effect=check_inventory),
            self.assertRaisesRegex(
                canary.CanaryError, "canary-inventory-mismatch"
            ),
        ):
            canary.verify_candidate_image(
                fixture,
                package,
                os.environ["ANECHOIC_IMAGE"],
                run_id="inventory",
                selection=selection,
            )
        self.assertEqual(["ready"], observed)

    def _project(self):
        root = Path.cwd()
        scratch = root / ".anechoic_tmp"
        scratch.mkdir(exist_ok=True)
        fixture = Path(
            self.enterContext(
                TemporaryDirectory(prefix="packaged-smoke-", dir=scratch)
            )
        ).resolve()
        control = fixture / "_anechoic_anechoic"
        control.mkdir()
        name = "AN-S-3037-SPEC-PROJECT_MANIFEST--declare-anechoic.md"
        raw = (root / name).read_bytes()
        (fixture / name).write_bytes(raw)
        meta = yaml.safe_load(raw.decode().split("\n---\n", 1)[0])
        (control / "AN-S-990001-SPEC-AXIOM--invalid-fixture.md").write_text(
            "Carrier with a missing Header.\n"
        )
        stage = fixture / ".anechoic_tmp/simple_local_release/inventory-stage"
        stage.mkdir(parents=True, mode=0o700)
        package = stage / "package"
        package.mkdir()
        selection = {
            "control_root": control.name,
            "manifest_path": name,
            "manifest_ref": f"AN-S-3037@{meta['state']['version']}",
            "manifest_sha256": sha256(raw).hexdigest(),
            "project_name": "Anechoic",
            "project_prefix": "AN",
            "query_enabled": True,
        }
        return fixture, package, selection
