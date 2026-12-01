"""Test-only declarations; these IDs are not Project allocations."""

import json
import os
import subprocess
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
            declarations = [
                (900001, "Issue", _TICKET, "is_narrower_than", issue)
            ]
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
            for (
                identifier,
                subject,
                path,
                relation,
                declaration,
            ) in declarations:
                (
                    folder
                    / f"AN-S-{identifier}-CONT-MANIFEST_NODE--fixture.md"
                ).write_text(
                    _carrier(identifier, subject, path, relation, declaration)
                )
            for identifier, owner, terminal in (
                (900009, "Task", ("done", "canceled")),
                (900010, "Issue", ("resolved", "canceled")),
            ):
                groups = {"in_queue": "Current", "active": "Current"}
                groups.update({status: "Complete" for status in terminal})
                declaration = (
                    f"from anechoic.model import Atom, Property, {owner}\n\n"
                    f"class Fixture{owner}Status(Property):\n"
                    "    name = 'Status'\n"
                    "    bearer = Atom.Header.State\n"
                    f"    property.applies_to = ({owner},)\n"
                    f"    property.value.groups = {groups!r}"
                )
                text = _carrier(
                    identifier,
                    "Status",
                    _TICKET + f"//{owner}.Header.State",
                    "is_property_of",
                    declaration,
                )
                text = text.replace(
                    "template: manifest_node", "template: manifest_property"
                )
                (
                    folder
                    / f"AN-S-{identifier}-CONT-MANIFEST_PROPERTY--fixture.md"
                ).write_text(text)
            stage = root / "stage"
            stage.mkdir()
            lean = os.environ.get("LEAN_BIN") or shutil.which("lean")
            write_model(stage, snapshot, verify_lean=bool(lean))
            descriptor = json.loads((stage / "model.json").read_text())
            for name in ("Issue", "AnalysisReport", "WorkLog", "SpecProposal"):
                self.assertIn(name, descriptor["class_modules"])
            bindings = descriptor["bindings"]["declarations"]

            def status_values(suffix):
                matches = [
                    set(declaration["arguments"]["allowed_values"])
                    for _, declaration in bindings
                    if declaration["arguments"].get("entity_name") == "Status"
                    and any(
                        path.endswith(suffix)
                        for path in declaration["arguments"].get(
                            "applies_to_entity_classes", ()
                        )
                    )
                ]
                self.assertEqual(len(matches), 1)
                return matches[0]

            task_statuses = status_values("//Ticket//Task")
            issue_statuses = status_values("//Ticket//Issue")
            spec_statuses = status_values("//Specification")
            ticket_statuses = status_values("//Ticket")
            self.assertEqual(
                task_statuses,
                {
                    "draft",
                    "archived",
                    "in_queue",
                    "active",
                    "done",
                    "canceled",
                },
            )
            self.assertEqual(
                issue_statuses,
                {
                    "draft",
                    "archived",
                    "in_queue",
                    "active",
                    "resolved",
                    "canceled",
                },
            )
            from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.occ_model_sources import (
                read_occ_model_sources,
            )
            from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.occ_transitions import (
                compile_allowed_transitions,
            )
            from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.occ_workflows import (
                bind_transition_workflows,
            )

            sources = read_occ_model_sources(snapshot, c9)
            scopes = {
                "spec": ("spec", spec_statuses, ()),
                "task": ("ticket", task_statuses, ()),
                "issue": ("ticket", issue_statuses, ()),
                "epic": ("ticket", task_statuses, ("task",)),
                "sub_epic": ("ticket", task_statuses, ("task", "epic")),
                "standalone_ticket_asset": ("ticket", ticket_statuses, ()),
                "contained_ticket_asset": ("ticket", ticket_statuses, ()),
            }
            edges = compile_allowed_transitions(sources[0][2], scopes)
            workflows = bind_transition_workflows(sources[1][2], scopes, edges)
            self.assertIn(("task", "direct", "active", "done"), edges)
            self.assertIn(
                ("sub_epic", "task_closure", "in_queue", "canceled"), edges
            )
            self.assertNotIn(("task", "direct", "in_queue", "canceled"), edges)
            self.assertNotIn(
                ("contained_ticket_asset", "direct", "active", "done"), edges
            )
            self.assertEqual(len(workflows), len(edges))
            if lean:
                values = ", ".join(
                    json.dumps("|".join(edge)) for edge in edges
                )
                definition = f"def edges : List String := [{values}]\n"
                proof = root / "LifecycleEdges.lean"
                proof.write_text(
                    definition
                    + 'example : "task|direct|active|done" ∈ edges := by decide\n'
                    + 'example : "sub_epic|task_closure|in_queue|canceled" ∈ edges := by decide\n'
                    + 'example : "task|direct|in_queue|canceled" ∉ edges := by decide\n'
                )
                checked = subprocess.run(
                    [lean, str(proof)],
                    capture_output=True,
                    text=True,
                    timeout=60,
                    check=False,
                )
                self.assertEqual(
                    checked.returncode, 0, checked.stdout + checked.stderr
                )
                proof.write_text(
                    definition
                    + 'example : "task|direct|in_queue|canceled" ∈ edges := by decide\n'
                )
                refused = subprocess.run(
                    [lean, str(proof)],
                    capture_output=True,
                    text=True,
                    timeout=60,
                    check=False,
                )
                self.assertNotEqual(refused.returncode, 0)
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
