"""Test-only declarations; these IDs are not Project allocations."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.compiler import (
    write_model,
)

_TICKET = "Model/Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket"


def _carrier(identifier, subject, path, relation, declaration):
    return f"""---
atom_family: SPEC
atom_id: AN-S-{identifier}
concern:
  subject: {subject}
  path: {path}
  relation: {relation}
container:
  component: C9
tier: 2
context:
  template: manifest_node
  lens: DOM/CONT
state:
  status: active
  version: 1
  updated_at: '2026-12-01T00:00:00+00:00'
---
## Summary

Test-only subtype declaration

## Formal Manifest

```python anechoic-edsl
{declaration}
```
"""


class TicketSubtypeFixtureTests(unittest.TestCase):
    def test_synthetic_subtypes_compile_in_isolated_real_model(self):
        control = Path(__file__).resolve().parents[7] / "_anechoic_anechoic"
        relative = Path("ONTOLOGY_SCORE_C82/CONTINUANT_PITCHFORK_C9")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            snapshot = root / "snapshot"
            c9 = snapshot / relative
            shutil.copytree(control / relative, c9)
            shutil.copytree(
                control / "__PROJECT_CONFIG/CUSTOM_MODEL",
                snapshot / "__PROJECT_CONFIG/CUSTOM_MODEL",
            )
            folder = c9 / "_DOM/CONT"
            issue = "from anechoic.model import TicketAtom\n\nclass Issue(TicketAtom):\n    pass"
            declarations = [(900001, "Issue", _TICKET, "is_narrower_than", issue)]
            for identifier, name, template in (
                (900002, "AnalysisReport", "analysis_report"),
                (900003, "WorkLog", "work_log"),
                (900004, "SpecProposal", "spec_proposal"),
            ):
                body = (
                    "from anechoic.formal_claims import value\n"
                    "from anechoic.model import TicketAtom\n\n"
                    f"class {name}(TicketAtom):\n    node.template = value(fixed='{template}')"
                )
                declarations.append(
                    (
                        identifier,
                        f"Template := {template}",
                        _TICKET + "//.Header.Context",
                        ".",
                        body,
                    )
                )
            for identifier, name, template in (
                (900005, "Problem", "problem"),
                (900006, "Question", "question"),
                (900007, "CodeSpecMismatch", "code_spec_mismatch"),
                (900008, "Opportunity", "opportunity"),
            ):
                body = (
                    "from anechoic.formal_claims import value\n"
                    "from anechoic.model import Issue\n\n"
                    f"class {name}(Issue):\n    node.template = value(fixed='{template}')"
                )
                declarations.append(
                    (
                        identifier,
                        f"Template := {template}",
                        _TICKET + "//Issue//.Header.Context",
                        ".",
                        body,
                    )
                )
            for identifier, subject, path, relation, declaration in declarations:
                (
                    folder / f"AN-S-{identifier}-CONT-MANIFEST_NODE--fixture.md"
                ).write_text(_carrier(identifier, subject, path, relation, declaration))
            stage = root / "stage"
            stage.mkdir()
            write_model(stage, snapshot)
            descriptor = json.loads((stage / "model.json").read_text())
            for name in ("Issue", "AnalysisReport", "WorkLog", "SpecProposal"):
                self.assertIn(name, descriptor["class_modules"])
            bindings = descriptor["bindings"]["declarations"]
            for value in (
                "analysis_report",
                "work_log",
                "spec_proposal",
                "problem",
                "question",
                "code_spec_mismatch",
                "opportunity",
            ):
                self.assertTrue(
                    any(
                        value in row[1]["arguments"].get("allowed_values", ())
                        for row in bindings
                    )
                )
