"""Exercise keyword declarations through the active Model compiler."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ..manifest_compiler_CS1.manifest_compiler_CS1__shared import (
    read_active_model_sources,
)
from ..assembly.model_class_assembly import assemble_model_classes
from ..native.native_manifest_model import compile_native_bindings


_MODEL = "MODEL//ANECHOIC <+ "
_PROPERTY_RELATION = (
    "---\nidentity:\n  atom_id: AN-S-100\n"
    "context:\n  container:\n    component: C9\n  viewpoint: SPEC\n"
    "state:\n  status: active\n  version: 1\n---\n"
    f"## Claim scope\n\n{_MODEL}Graph/Relation//IS_PROPERTY_OF\n\n"
    "## Claim\n\n### Formal Claim\n\n```python\n"
    "from anechoic.formal_claims import declare_relation\n"
    "declare_relation(relation_name='IS_PROPERTY_OF', "
    "source_endpoint={'level': 'model_entities'}, "
    "target_endpoint={'level': 'model_entities'})\n```\n"
)
_TYPED = [
    (
        "node",
        _MODEL + "Graph/Node",
        "primary_entity(name=Node)",
        "manifest_node",
    ),
    (
        "entity",
        _MODEL + "Graph/Node//Example",
        "primary_entity(name=Example, parent=Node, identity=stable_id)",
        "manifest_node",
    ),
    (
        "id",
        _MODEL + "Graph/Node//Example.Stable ID",
        "from anechoic.model import Example\n"
        "property(name='Stable ID', bearer=Example, value_format=str)",
        "manifest_node",
    ),
    (
        "axis",
        _MODEL + "Graph/Node >| Perspective",
        "from anechoic.model import Node\n"
        "axis(name=Perspective, bearer=Node, allowed_values=('To Be', 'As Is'))",
        "manifest_node",
    ),
    (
        "assignment",
        _MODEL + "Graph/Node.Perspective Assignment",
        "set_axis_branch(parent=Node, axis_name=Perspective, value='To Be')",
        "manifest_node",
    ),
    ("graph", _MODEL + "Graph", "primary_entity(name=Graph)", "manifest_node"),
]


class KeywordModelDeclarationsTests(unittest.TestCase):
    def compile(self, rows):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            component = root / "META_ONTOLOGY_C9"
            component.mkdir()
            (component / "AN-S-100-SPEC--is-property-of.md").write_text(
                _PROPERTY_RELATION, encoding="utf-8"
            )
            for number, (name, subject, claim, template) in enumerate(rows, 1):
                atom_id = f"AN-S-{number}"
                (component / f"{atom_id}-SPEC--{name}.md").write_text(
                    f"---\nidentity:\n  atom_id: {atom_id}\n"
                    "context:\n  container:\n    component: C9\n"
                    f"  viewpoint: SPEC\n  template: {template}\n"
                    "state:\n  status: active\n  version: 1\n---\n"
                    f"## Claim scope\n\n{subject}\n\n"
                    f"## Formal Manifest\n\n```python anechoic-edsl\n"
                    f"{claim}\n```\n",
                    encoding="utf-8",
                )
            return read_active_model_sources(root, component)

    def test_resolves_declared_property_and_branch_inheritance(self):
        records = self.compile(_TYPED.copy())
        source = assemble_model_classes(claim for _, _, claim in records)
        self.assertIn("class Example(Node)", source)
        self.assertIn("stable_id: str", source)
        bindings = compile_native_bindings(records, {})
        declarations = dict(bindings["declarations"])
        example = declarations[_MODEL + "Graph/Node//Example"]["arguments"]
        self.assertEqual(example["axes"], {"Perspective": "To Be"})

    def test_rejects_fields_outside_the_primary_identity_claim(self):
        path = _MODEL + "Graph/Node//Example"
        for declaration in (
            "primary_entity(Example, parent=Node)",
            "primary_entity(name=Example, parent=Node, content=body)",
            "primary_entity(name=Example, parent=Node, identity='stable_id')",
        ):
            rows = _TYPED.copy()
            rows[1] = ("entity", path, declaration, "manifest_node")
            with (
                self.subTest(declaration=declaration),
                self.assertRaises(ValueError),
            ):
                self.compile(rows)

    def test_rejects_unresolved_identity_and_duplicate_assignment(self):
        rows = _TYPED.copy()
        rows.pop(2)
        records = self.compile(rows)
        with self.assertRaisesRegex(
            ValueError, "identity Property does not exist"
        ):
            assemble_model_classes(claim for _, _, claim in records)
        with self.assertRaisesRegex(ValueError, "duplicate branch assignment"):
            self.compile([*_TYPED, _TYPED[-2]])

    def test_nearest_branch_wins_and_requires_a_node(self):
        source, scope, claim, kind = _TYPED[-2]
        override = (
            "override",
            _MODEL + "Graph/Node//Example.Perspective Assignment",
            claim.replace("parent=Node", "parent=Example").replace(
                "value='To Be'", "value='As Is'"
            ),
            kind,
        )
        records = self.compile([*_TYPED, override])
        declarations = dict(
            compile_native_bindings(records, {})["declarations"]
        )
        example = declarations[_MODEL + "Graph/Node//Example"]["arguments"]
        self.assertEqual(example["axes"], {"Perspective": "As Is"})
        outside = (
            source,
            scope,
            claim.replace("parent=Node", "parent=Graph"),
            kind,
        )
        with self.assertRaisesRegex(ValueError, "outside the Node hierarchy"):
            self.compile([*_TYPED[:-2], outside, _TYPED[-1]])
