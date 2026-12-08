from importlib import import_module
import shutil
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

find_ontology_component = import_module(
    "FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.model.model_ontology_path__pub"
).find_ontology_component
read_active_model_sources = import_module(
    "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75."
    "LAYER_2_FORMAL_MODEL_C51."
    "FEATURE_FORMAL_MODEL_GENERATOR."
    "manifest_compiler_CS1."
    "manifest_compiler_CS1__shared"
).read_active_model_sources
_NativeModel = import_module(
    "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75."
    "LAYER_2_FORMAL_MODEL_C51."
    "FEATURE_FORMAL_MODEL_GENERATOR."
    "native.native_manifest_model"
)._NativeModel

ROOT = Path(__file__).resolve().parents[6]
AXIOM = """---
atom_family: PROJECT_CONFIG
atom_id: AN-C-3193
structure:
  container:
    component: C00
context:
  template: manifest_node
state:
  status: active
  version: 4
  updated_at: '2026-11-24T15:59:19+00:00'
---
## Formal Manifest

```python anechoic-edsl
from anechoic.formal_claims import value
from anechoic.model import Viewpoint, Project, SpecAtom
class Axiom(SpecAtom):
    tier = value(fixed=0)
    viewpoint = value(fixed=Viewpoint.SPEC)
    container_type = value(fixed=Project)
```
"""


class TypedNodePilotTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.ontology = self.root / "LAYER_1_META_ONTOLOGY_C9"
        source = find_ontology_component(ROOT / "_anechoic_anechoic")
        self.assertIsNotNone(source)
        shutil.copytree(source, self.ontology)
        custom = self.root / "__PROJECT_CONFIG" / "CUSTOM_MODEL"
        custom.mkdir(parents=True)
        self.source = custom / "AN-C-3193-MANIFEST_NODE--axiom.md"
        self.source.write_text(AXIOM)

    def model(self):
        return _NativeModel(
            records=read_active_model_sources(self.root, self.ontology)
        )

    def test_axiom_values_and_container(self):
        model = self.model()
        project = model._validate("Project", {}, {})
        fields = {
            "atom_family": "SPEC",
            "atom_id": "AN-S-111",
            "container": {"component": "C00"},
            "version": 1,
            "status": "active",
            "updated_at": datetime.now(timezone.utc),
            "tier": 0,
            "viewpoint": "SPEC",
            "summary": "Example Axiom",
        }
        model._validate("Axiom", fields, {"IS_CONTAINED_BY": [project]})
        model._validate(
            "Axiom",
            {k: v for k, v in fields.items() if k != "viewpoint"},
            {"IS_CONTAINED_BY": [project]},
        )
        for changed in ({**fields, "tier": 1}, {**fields, "viewpoint": "QA"}):
            with self.assertRaises(ValueError):
                model._validate(
                    "Axiom", changed, {"IS_CONTAINED_BY": [project]}
                )
        for targets in ([], [project, project]):
            with self.assertRaises(ValueError):
                model._validate("Axiom", fields, {"IS_CONTAINED_BY": targets})
        self.source.write_text(AXIOM.replace("Viewpoint.SPEC", "Viewpoint.UNKNOWN"))
        with self.assertRaises(ValueError):
            self.model()

    def test_default_is_overrideable(self):
        self.source.write_text(
            AXIOM.replace("tier = value(fixed=0)", "tier = value(default=0)")
        )
        model = self.model()
        project = model._validate("Project", {}, {})
        fields = {
            "atom_family": "SPEC",
            "atom_id": "AN-S-111",
            "container": {"component": "C00"},
            "version": 1,
            "status": "active",
            "updated_at": datetime.now(timezone.utc),
            "viewpoint": "SPEC",
            "summary": "Example Axiom",
        }
        self.assertEqual(
            model._validate(
                "Axiom", fields, {"IS_CONTAINED_BY": [project]}
            ).tier,
            0,
        )
        self.assertEqual(
            model._validate(
                "Axiom", {**fields, "tier": 1}, {"IS_CONTAINED_BY": [project]}
            ).tier,
            1,
        )

    def test_explicit_c9_scope_and_custom_derived_scope(self):
        lower_typed_node = import_module(
            "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75."
            "LAYER_2_FORMAL_MODEL_C51."
            "FEATURE_FORMAL_MODEL_GENERATOR."
            "manifest_compiler_CS1.typed.typed_node_lowering"
        ).lower_typed_node

        records = read_active_model_sources(self.root, self.ontology)
        text = (
            "from anechoic.model import SpecAtom\n"
            "class MyNode(SpecAtom):\n    pass\n"
        )
        explicit = (
            "MODEL//ANECHOIC <+ Node//Artifact//Atom//Spec Atom//My Node"
        )
        self.assertEqual(
            lower_typed_node(text, records, explicit)[0][0], explicit
        )
        self.assertTrue(
            lower_typed_node(text, records)[0][0].endswith("//MyNode")
        )

    def test_lowering_display_name_and_direct_inherited_property(self):
        lower_typed_node = import_module(
            "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75."
            "LAYER_2_FORMAL_MODEL_C51."
            "FEATURE_FORMAL_MODEL_GENERATOR."
            "manifest_compiler_CS1.typed.typed_node_lowering"
        ).lower_typed_node

        records = read_active_model_sources(self.root, self.ontology)
        base = (
            "from anechoic.formal_claims import value\n"
            "from anechoic.model import Project, SpecAtom\n"
        )
        scope = (
            "MODEL//ANECHOIC <+ Node//Artifact//Atom//Spec Atom//Example Node"
        )
        text = base + (
            "class ExampleNode(SpecAtom):\n"
            "    container_type = value(fixed=Project)\n"
            '    encapsulation = value(fixed="white_box")\n'
        )
        lowered = lower_typed_node(text, records, scope)
        self.assertIn("entity_name='Example Node Constraints'", lowered[1][1])
        self.assertEqual(lowered[2][0], scope + ".Encapsulation")
