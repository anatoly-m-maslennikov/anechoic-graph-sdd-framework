"""Diagnostic examples for review, not Project Config admission policy."""

import tomllib
import unittest
from pathlib import Path

from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.occ_model_sources import (
    read_occ_model_sources,
)
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.occ_transitions import (
    compile_allowed_transitions,
)
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.occ_workflows import (
    bind_transition_workflows,
)


class ProjectMergeDiagnostic(unittest.TestCase):
    def test_duplicate_base_edge_and_workflow_are_local_and_idempotent(self):
        control = Path(__file__).resolve().parents[7] / "_anechoic_anechoic"
        ontology = control / "ONTOLOGY_SCORE_C82/CONTINUANT_PITCHFORK_C9"
        sources = read_occ_model_sources(control, ontology)
        tasks = {"draft", "archived", "in_queue", "active", "done", "canceled"}
        scopes = {
            "spec": ("spec", {"draft", "archived", "ready", "active"}, ()),
            "task": ("ticket", tasks, ()),
            "epic": ("ticket", tasks, ("task",)),
            "issue": (
                "ticket",
                {
                    "draft",
                    "archived",
                    "in_queue",
                    "active",
                    "resolved",
                    "canceled",
                },
                (),
            ),
            "standalone_ticket_asset": ("ticket", tasks | {"resolved"}, ()),
        }
        base_edges = compile_allowed_transitions(sources[0][2], scopes)
        base_workflows = {
            edge: effects
            for edge, _, effects in bind_transition_workflows(
                sources[1][2], scopes, base_edges
            )
        }

        # Diagnostic policy: a Project may restate, but cannot add, a base edge.
        def diagnostic_edges(project_edges):
            for edge in project_edges:
                if edge not in base_edges:
                    raise ValueError(
                        "Project edge is not admitted by Ontology"
                    )
            return set(base_edges), {
                edge: "project-a" for edge in project_edges
            }

        def declared_edges(text):
            rules = tomllib.loads(text).get("direct", {})
            return [
                (scope, "direct", source, target)
                for scope, transitions in rules.items()
                for source, targets in transitions.items()
                for target in targets
            ]

        task_edge = ("task", "direct", "active", "done")
        a_edges, a_provenance = diagnostic_edges(
            declared_edges('[direct.task]\nactive = ["done"]')
        )
        b_edges, b_provenance = diagnostic_edges([])
        self.assertEqual(a_edges, b_edges)
        self.assertEqual(a_provenance, {task_edge: "project-a"})
        self.assertEqual(b_provenance, {})
        with self.assertRaisesRegex(ValueError, "not admitted"):
            diagnostic_edges(
                declared_edges('[direct.task]\nin_queue = ["canceled"]')
            )

        # Diagnostic policy: a same-scope duplicate must have identical effects.
        epic_edge = ("epic", "direct", "draft", "active")
        base_effects = base_workflows[epic_edge]

        def diagnostic_workflow(effects):
            if effects != base_effects:
                raise ValueError("competing same-specificity Workflow")
            return base_effects

        project_rule = tomllib.loads("""
[workflows.epic.project_publish]
sources = ["draft"]
target = "active"
effects = [
  "apply_replacement",
  "apply_summary_identity",
  "rebind_current_children_on_epic_rekey",
  "advance_eligible_draft_descendants_on_initial_epic_publication",
]
""")["workflows"]["epic"]["project_publish"]
        self.assertEqual(
            diagnostic_workflow(project_rule["effects"]),
            base_workflows[epic_edge],
        )
        with self.assertRaisesRegex(ValueError, "competing"):
            diagnostic_workflow(project_rule["effects"][:-1])
