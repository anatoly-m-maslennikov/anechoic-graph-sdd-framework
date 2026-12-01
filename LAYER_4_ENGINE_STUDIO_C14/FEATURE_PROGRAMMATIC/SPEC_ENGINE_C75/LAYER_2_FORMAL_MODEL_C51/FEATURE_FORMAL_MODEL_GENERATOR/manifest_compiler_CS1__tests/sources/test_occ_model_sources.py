import shutil
import tempfile
import unittest
from pathlib import Path

from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.occ_model_sources import (
    read_occ_model_sources,
)


class OccurrentSourceTests(unittest.TestCase):
    def test_real_sources_and_rejected_malformed_source(self):
        control = Path(__file__).resolve().parents[7] / "_anechoic_anechoic"
        ontology = control / "ONTOLOGY_SCORE_C82" / "CONTINUANT_PITCHFORK_C9"
        records = read_occ_model_sources(control, ontology)
        self.assertEqual(
            [
                (Path(source.split("@")[0]).name.split("-")[2], template)
                for source, template, _ in records
            ],
            [
                ("5256", "manifest_allowed_transitions"),
                ("5257", "manifest_transition_workflows"),
            ],
        )
        self.assertEqual(records[0][2]["direct"]["spec"]["ready"], ["active", "draft"])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            component = root / "ONTOLOGY_SCORE_C82" / "CONTINUANT_PITCHFORK_C9"
            shutil.copytree(ontology / "_DOM" / "OCC", component / "_DOM" / "OCC")
            path = next((component / "_DOM" / "OCC").glob("AN-S-5256-*.md"))
            original = path.read_text()
            path.write_text(original.replace("```toml", "```yaml"))
            with self.assertRaisesRegex(ValueError, "one TOML fence"):
                read_occ_model_sources(root, component)
            path.write_text(original.replace("lens: DOM/OCC", "lens: DOM/CONT"))
            with self.assertRaisesRegex(ValueError, "invalid Occurrent Model source"):
                read_occ_model_sources(root, component)
            path.write_text(original.replace("manifest_allowed_transitions", "manifest_unknown"))
            with self.assertRaisesRegex(ValueError, "unsupported Occurrent"):
                read_occ_model_sources(root, component)


class TransitionAdmissionTests(unittest.TestCase):
    def test_real_edges_and_negative_controls(self):
        from copy import deepcopy

        from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.occ_transitions import (
            compile_allowed_transitions,
        )

        control = Path(__file__).resolve().parents[7] / "_anechoic_anechoic"
        ontology = control / "ONTOLOGY_SCORE_C82" / "CONTINUANT_PITCHFORK_C9"
        manifest = read_occ_model_sources(control, ontology)[0][2]
        scopes = {
            "spec": ("spec", {"draft", "ready", "active", "archived"}, ()),
            "task": (
                "ticket",
                {"draft", "in_queue", "active", "done", "canceled", "archived"},
                (),
            ),
            "epic": (
                "ticket",
                {"draft", "in_queue", "active", "done", "canceled", "archived"},
                ("task",),
            ),
            "sub_epic": (
                "ticket",
                {"draft", "in_queue", "active", "done", "canceled", "archived"},
                ("task", "epic"),
            ),
            "issue": (
                "ticket",
                {"draft", "in_queue", "active", "resolved", "canceled", "archived"},
                (),
            ),
            "standalone_ticket_asset": (
                "ticket",
                {
                    "draft",
                    "in_queue",
                    "active",
                    "done",
                    "resolved",
                    "canceled",
                    "archived",
                },
                (),
            ),
        }
        edges = compile_allowed_transitions(manifest, scopes)
        self.assertIn(("task", "task_closure", "active", "canceled"), edges)
        self.assertIn(("task", "direct", "active", "canceled"), edges)
        self.assertIn(("epic", "task_closure", "in_queue", "canceled"), edges)
        self.assertIn(("sub_epic", "direct", "active", "done"), edges)
        self.assertNotIn(("task", "direct", "in_queue", "canceled"), edges)
        self.assertNotIn(("issue", "direct", "active", "done"), edges)
        for group, source, target in (
            ("task", "archived", "active"),
            ("task", "done", "draft"),
            ("issue", "active", "unknown"),
        ):
            invalid = deepcopy(manifest)
            invalid["direct"][group][source] = [target]
            with self.assertRaises(ValueError):
                compile_allowed_transitions(invalid, scopes)

    def test_lean_checks_direct_and_closure_edges(self):
        import json
        import os
        import shutil
        import subprocess

        from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.occ_transitions import (
            compile_allowed_transitions,
        )

        lean = os.environ.get("LEAN_BIN") or shutil.which("lean")
        if not lean:
            self.skipTest("Lean executable is missing")
        control = Path(__file__).resolve().parents[7] / "_anechoic_anechoic"
        ontology = control / "ONTOLOGY_SCORE_C82" / "CONTINUANT_PITCHFORK_C9"
        manifest = read_occ_model_sources(control, ontology)[0][2]
        scopes = {
            "spec": ("spec", {"draft", "ready", "active", "archived"}, ()),
            "task": (
                "ticket",
                {"draft", "in_queue", "active", "done", "canceled", "archived"},
                (),
            ),
            "epic": (
                "ticket",
                {"draft", "in_queue", "active", "done", "canceled", "archived"},
                ("task",),
            ),
            "sub_epic": (
                "ticket",
                {"draft", "in_queue", "active", "done", "canceled", "archived"},
                ("task", "epic"),
            ),
            "issue": (
                "ticket",
                {"draft", "in_queue", "active", "resolved", "canceled", "archived"},
                (),
            ),
            "standalone_ticket_asset": (
                "ticket",
                {
                    "draft",
                    "in_queue",
                    "active",
                    "done",
                    "resolved",
                    "canceled",
                    "archived",
                },
                (),
            ),
        }
        edges = compile_allowed_transitions(manifest, scopes)
        values = ", ".join(json.dumps("|".join(edge)) for edge in edges)
        definition = f"def edges : List String := [{values}]\n"
        good = (
            definition
            + """
example : "task|direct|active|done" ∈ edges := by decide
example : "task|direct|active|canceled" ∈ edges := by decide
example : "task|task_closure|in_queue|canceled" ∈ edges := by decide
example : "epic|task_closure|in_queue|canceled" ∈ edges := by decide
example : "sub_epic|direct|active|done" ∈ edges := by decide
example : "task|direct|in_queue|canceled" ∉ edges := by decide
example : "issue|direct|active|done" ∉ edges := by decide
example : "task|direct|archived|active" ∉ edges := by decide
"""
        )
        with tempfile.TemporaryDirectory() as directory:
            proof = Path(directory) / "Transitions.lean"
            proof.write_text(good)
            result = subprocess.run(
                [lean, str(proof)],
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            proof.write_text(
                definition
                + 'example : "task|direct|in_queue|canceled" ∈ edges := by decide\n'
            )
            result = subprocess.run(
                [lean, str(proof)],
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )
            self.assertNotEqual(result.returncode, 0)

    def test_real_workflows_bind_only_admitted_edges(self):
        from copy import deepcopy

        from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.occ_transitions import (
            compile_allowed_transitions,
        )
        from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.occ_workflows import (
            bind_transition_workflows,
        )

        control = Path(__file__).resolve().parents[7] / "_anechoic_anechoic"
        ontology = control / "ONTOLOGY_SCORE_C82" / "CONTINUANT_PITCHFORK_C9"
        sources = read_occ_model_sources(control, ontology)
        task_values = {"draft", "in_queue", "active", "done", "canceled", "archived"}
        scopes = {
            "spec": ("spec", {"draft", "ready", "active", "archived"}, ()),
            "task": ("ticket", task_values, ()),
            "epic": ("ticket", task_values, ("task",)),
            "sub_epic": ("ticket", task_values, ("task", "epic")),
            "issue": (
                "ticket",
                {"draft", "in_queue", "active", "resolved", "canceled", "archived"},
                (),
            ),
            "standalone_ticket_asset": (
                "ticket",
                {
                    "draft",
                    "in_queue",
                    "active",
                    "done",
                    "resolved",
                    "canceled",
                    "archived",
                },
                (),
            ),
        }
        edges = compile_allowed_transitions(sources[0][2], scopes)
        bound = {
            edge: (name, effects)
            for edge, name, effects in bind_transition_workflows(
                sources[1][2], scopes, edges
            )
        }
        self.assertIn(
            "advance_eligible_draft_descendants_on_initial_epic_publication",
            bound[("epic", "direct", "draft", "active")][1],
        )
        self.assertEqual(
            bound[("epic", "task_closure", "active", "canceled")],
            ("default", ["move_status"]),
        )
        invalid = deepcopy(sources[1][2])
        invalid["workflows"]["task"]["close"]["targets"].append("resolved")
        with self.assertRaisesRegex(ValueError, "not admitted"):
            bind_transition_workflows(invalid, scopes, edges)

    def test_captured_occ_rows_are_separate_and_fail_closed(self):
        from copy import deepcopy
        from types import SimpleNamespace

        from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.content.carrier_read__pub import (
            parse_carrier,
        )
        from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.model.model_capture import (
            _model_path,
        )
        from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.ingestion.model_ingestion import (
            ModelInputs,
            _records,
        )
        from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.occ_model_sources import (
            split_occ_model_rows,
        )

        control = Path(__file__).resolve().parents[7] / "_anechoic_anechoic"
        folder = control / "ONTOLOGY_SCORE_C82/CONTINUANT_PITCHFORK_C9/_DOM/OCC"
        rows = []
        for path in sorted(folder.glob("AN-S-525[67]-*.md")):
            carrier = parse_carrier(path.read_bytes(), path)
            source = path.relative_to(control).as_posix()
            rows.append(
                {
                    "source_path": source,
                    "exact_ref": path.name.split("-")[0]
                    + "-S-"
                    + path.name.split("-")[2]
                    + "@4",
                    "metadata": carrier.metadata,
                    "body": carrier.body,
                }
            )
        selection = SimpleNamespace(root=control.parent, control_root=control)
        for row in rows:
            self.assertTrue(
                _model_path(
                    selection,
                    (control / row["source_path"])
                    .relative_to(control.parent)
                    .as_posix(),
                )
            )
        continuant, occurrent = split_occ_model_rows(rows)
        self.assertEqual(continuant, [])
        self.assertEqual(len(occurrent), 2)
        invalid = deepcopy(rows)
        invalid[0]["exact_ref"] = "AN-S-5256@999"
        with self.assertRaisesRegex(ValueError, "invalid Occurrent"):
            split_occ_model_rows(invalid)
        unknown = deepcopy(rows[0])
        unknown["metadata"]["context"]["template"] = "manifest_unknown"
        with self.assertRaisesRegex(ValueError, "unsupported Occurrent"):
            split_occ_model_rows([unknown])
        draft = deepcopy(rows[0])
        draft["metadata"]["state"]["status"] = "draft"
        self.assertEqual(split_occ_model_rows([draft])[1], [])
        from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.active_model_sources import (
            compile_active_model_rows,
        )

        cont_text = """---
atom_family: SPEC
atom_id: AN-S-1
concern:
  subject: Graph
  path: Model
  relation: is_contained_by
container:
  component: C9
tier: 2
context:
  lens: DOM/CONT
  template: manifest_node
state:
  status: active
  version: 1
  updated_at: 2026-11-20T00:00:00Z
---
## Formal Manifest

```python anechoic-edsl
class Graph:
    pass
```
"""
        cont_path = Path("META_ONTOLOGY_C9/_DOM/CONT/AN-S-1-CONT--graph.md")
        cont = parse_carrier(cont_text.encode(), cont_path)
        cont_row = {
            "source_path": str(cont_path),
            "exact_ref": "AN-S-1@1",
            "metadata": cont.metadata,
            "body": cont.body,
        }
        selected, _ = split_occ_model_rows([cont_row, *rows])
        self.assertEqual(
            compile_active_model_rows(selected, has_c9=True),
            compile_active_model_rows([cont_row], has_c9=True),
        )
        inputs = ModelInputs(rows=rows, has_c9=True, issues=[], accepted_model=None)
        with self.assertRaisesRegex(ValueError, "admission incomplete"):
            _records(inputs, {}, {})

    def test_project_occ_source_selection_is_isolated(self):
        text = """---
atom_family: PROJECT_CONFIG
atom_id: AN-C-900001
structure:
  container:
    component: C00
context:
  template: manifest_allowed_transitions
  lens: DOM/OCC
state:
  status: active
  version: 1
  updated_at: '2026-12-01T00:00:00+00:00'
---
## Summary

Test-only Project transitions

## Formal Manifest

```toml
[direct.task]
active = ["done"]
```
"""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            project_a, project_b = root / "a", root / "b"
            for project in (project_a, project_b):
                (project / "ONTOLOGY_SCORE_C82/CONTINUANT_PITCHFORK_C9").mkdir(
                    parents=True
                )
            custom = project_a / "__PROJECT_CONFIG/CUSTOM_MODEL"
            custom.mkdir(parents=True)
            (custom / "AN-C-900001-OCC--test.md").write_text(text)
            selected_a = read_occ_model_sources(
                project_a,
                project_a / "ONTOLOGY_SCORE_C82/CONTINUANT_PITCHFORK_C9",
            )
            selected_b = read_occ_model_sources(
                project_b,
                project_b / "ONTOLOGY_SCORE_C82/CONTINUANT_PITCHFORK_C9",
            )
            self.assertEqual(len(selected_a), 1)
            self.assertEqual(selected_b, [])
            path = custom / "AN-C-900001-OCC--test.md"
            path.write_text(
                text.replace(
                    "manifest_allowed_transitions",
                    "manifest_transition_workflows",
                )
            )
            self.assertEqual(
                read_occ_model_sources(
                    project_a,
                    project_a / "ONTOLOGY_SCORE_C82/CONTINUANT_PITCHFORK_C9",
                )[0][1],
                "manifest_transition_workflows",
            )
            for malformed in (
                text.replace("  lens: DOM/OCC\n", ""),
                text.replace("component: C00", "component: C01"),
                text.replace("manifest_allowed_transitions", "manifest_node"),
            ):
                path.write_text(malformed)
                with self.assertRaises(ValueError):
                    read_occ_model_sources(
                        project_a,
                        project_a / "ONTOLOGY_SCORE_C82/CONTINUANT_PITCHFORK_C9",
                    )
            path.write_text(text.replace("lens: DOM/OCC", "lens: DOM/CONT"))
            with self.assertRaisesRegex(ValueError, "invalid Template, Label, or Lens"):
                read_occ_model_sources(
                    project_a,
                    project_a / "ONTOLOGY_SCORE_C82/CONTINUANT_PITCHFORK_C9",
                )
            path.write_text(
                text.replace("manifest_allowed_transitions", "manifest_node")
            )
            with self.assertRaisesRegex(ValueError, "invalid Template, Label, or Lens"):
                read_occ_model_sources(
                    project_a,
                    project_a / "ONTOLOGY_SCORE_C82/CONTINUANT_PITCHFORK_C9",
                )
