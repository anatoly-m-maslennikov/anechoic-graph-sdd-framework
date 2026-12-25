"""Focused rejection tests for the C213 canonical Model type index."""

import unittest

from ENGINE_STUDIO_C200.PROCESSORS_C204.PROJECT_STRUCTURE_C214.structure_engine__shared import (
    canonical_facet_templates,
    compile_structure,
)

IDENTITIES = (
    "project_declaration",
    "component_declaration",
    "declared_package",
    "import_declaration",
)
DECLARATIONS = (
    "component_declaration",
    "declared_package",
    "import_declaration",
)
RULES = ("policy", "behavior_trait")
SECTIONS = ["Formal Access", "Formal Contract", "Formal Solution"]


def published_model():
    templates = [
        {
            "id": identifier,
            "address": f"Graph/Declaration/{identifier}",
            "scope": "project",
            "sections": ["Formal Identity", *SECTIONS],
        }
        for identifier in IDENTITIES
    ] + [
        {
            "id": identifier,
            "address": f"Graph/Declaration/{identifier}",
            "scope": "project",
            "sections": ["Claim", "Formal Claim"],
        }
        for identifier in RULES
    ]

    def reference(identifier):
        return {"id": identifier, "address": f"Graph/Declaration/{identifier}"}

    return {
        "templates": templates,
        "canonical_model_schema": {
            "structure_model": {
                "identity_templates": [
                    reference(identifier) for identifier in IDENTITIES
                ]
            },
            "architecture_formal_spec_model": {
                "rule_templates": [
                    reference(identifier) for identifier in RULES
                ],
                "declaration_templates": [
                    reference(identifier) for identifier in DECLARATIONS
                ],
                "sections": SECTIONS[:],
            },
        },
    }


class CanonicalModelSchemaTests(unittest.TestCase):
    def test_structure_rejects_missing_identity_facet(self):
        model = published_model()
        model["canonical_model_schema"]["structure_model"][
            "identity_templates"
        ].pop()
        with self.assertRaisesRegex(
            ValueError, "canonical Structure identity"
        ):
            compile_structure(model, [], query=lambda *_: [])

    def test_structure_rejects_wrong_template_reference(self):
        model = published_model()
        model["canonical_model_schema"]["structure_model"][
            "identity_templates"
        ][0]["address"] = "wrong"
        with self.assertRaisesRegex(
            ValueError, "differs from the published Model"
        ):
            compile_structure(model, [], query=lambda *_: [])

    def test_formal_spec_rejects_missing_section_and_wrong_layout(self):
        model = published_model()
        from ARCHITECTURE_C215.formal_spec_engine__shared import compile_formal_specs

        model["canonical_model_schema"]["architecture_formal_spec_model"][
            "sections"
        ].remove("Formal Access")
        with self.assertRaisesRegex(
            ValueError, "canonical Formal Spec declarations or sections"
        ):
            compile_formal_specs(
                model, None, {}, {}, [], None, None, query=lambda *_: []
            )
        model = published_model()
        model["templates"][2]["sections"].remove("Formal Contract")
        with self.assertRaisesRegex(
            ValueError, "missing or reorders a required section"
        ):
            compile_formal_specs(
                model, None, {}, {}, [], None, None, query=lambda *_: []
            )
        model = published_model()
        model["templates"][2]["sections"][-2:] = list(
            reversed(model["templates"][2]["sections"][-2:])
        )
        with self.assertRaisesRegex(ValueError, "reorders a required section"):
            compile_formal_specs(
                model, None, {}, {}, [], None, None, query=lambda *_: []
            )

    def test_formal_spec_rejects_missing_rule_template(self):
        from ARCHITECTURE_C215.formal_spec_engine__shared import compile_formal_specs

        model = published_model()
        model["canonical_model_schema"]["architecture_formal_spec_model"][
            "rule_templates"
        ].pop()
        with self.assertRaisesRegex(
            ValueError, "canonical Policy or Behavior Trait Templates"
        ):
            compile_formal_specs(
                model, None, {}, {}, [], None, None, query=lambda *_: []
            )

    def test_legacy_formal_spec_index_is_accepted_only_without_the_new_field(
        self,
    ):
        from ARCHITECTURE_C215.formal_spec_engine__shared import (
            declaration_template_index,
        )

        model = published_model()
        name = "architecture_formal_spec_model"
        facet = model["canonical_model_schema"][name]
        expected = declaration_template_index(model, name, SECTIONS)
        facet["manifest_templates"] = facet.pop("declaration_templates")
        self.assertEqual(
            declaration_template_index(model, name, SECTIONS), expected
        )
        facet["declaration_templates"] = facet["manifest_templates"]
        with self.assertRaisesRegex(
            ValueError, "ambiguous Formal Spec template indexes"
        ):
            declaration_template_index(model, name, SECTIONS)

    def test_null_index_is_not_a_legacy_export(self):
        model = published_model()
        model["canonical_model_schema"] = None
        with self.assertRaisesRegex(
            ValueError, "canonical structure_model facet"
        ):
            compile_structure(model, [], query=lambda *_: [])

    def test_legacy_export_is_explicitly_accepted(self):
        model = published_model()
        del model["canonical_model_schema"]
        self.assertIsNone(
            canonical_facet_templates(
                model,
                "structure_model",
                "identity_templates",
                ("Formal Identity",),
            )
        )


if __name__ == "__main__":
    unittest.main()
