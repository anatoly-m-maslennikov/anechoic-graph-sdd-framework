"""Check the historical C16 exact-Draft declaration and Solution in Lean."""

import os
from pathlib import Path
import shutil
import unittest

from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75._package__shared import (
    verify_formal_chain,
)

ROOT = Path(__file__).resolve().parents[7]
BASE = "_anechoic_anechoic/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/"
MANIFEST = {
    "path": BASE
    + "01_draft/AN-S-3056@68-draft-SPEC-COMPONENT_MANIFEST--declare-tools.md",
    "atom_id": "AN-S-3056",
    "version": 68,
    "status": "draft",
    "container_component": "C15",
}
SOLUTION = {
    "path": BASE + "FEATURE_TOOLS_C16/01_draft/AN-S-5042@1-draft-DES-SOLUTION"
    "--update-one-exact-draft.md",
    "atom_id": "AN-S-5042",
    "version": 1,
    "status": "draft",
    "container_component": "C16",
}


class GeneratedExactDraftTests(unittest.TestCase):
    def test_generated_outcomes(self):
        lean = os.environ.get("LEAN_BIN") or shutil.which("lean")
        if not lean:
            self.skipTest("Lean unavailable")
        report = verify_formal_chain(
            ROOT,
            "C16",
            MANIFEST,
            solution=SOLUTION,
            action="update_exact_draft",
            lean=lean,
        )
        self.assertEqual("compared", report["outcome"], report)
        facts = report["evidence"]["coverage"]
        self.assertTrue(
            all(fact["status"] == "matched" for fact in facts), facts
        )
        cases = {
            fact["output"]
            for fact in facts
            if fact.get("direction") == "manifest_solution"
        }
        self.assertEqual(
            {
                "completed",
                "preflight_rejected",
                "write_rejected",
                "effect_uncertain",
            },
            cases,
        )
