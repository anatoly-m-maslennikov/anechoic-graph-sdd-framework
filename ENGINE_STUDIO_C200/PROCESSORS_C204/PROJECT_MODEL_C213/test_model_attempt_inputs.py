"""Pinned provenance receipts for the regular C213 Project Model input shape."""

import unittest

from .lean_engine.project_declarations import SourceRevision
from .model_attempt_inputs import capture_project_model_attempt_inputs
from .project_config_inputs import PublishedDeclaration


class ProjectModelAttemptInputsTests(unittest.TestCase):
    def _declarations(self, *, first_ref="AN-PC-1000@1", first_formal=None):
        return (
            PublishedDeclaration(
                SourceRevision("project/axiom.md", first_ref),
                "project_axiom",
                "ONT/CONT",
                "Project axiom",
                "A prose explanation.",
                "def project_axiom := True\n"
                if first_formal is None
                else first_formal,
            ),
            PublishedDeclaration(
                SourceRevision("project/rule.md", "AN-PC-1001@3"),
                "project_rule",
                "ONT/CONT",
                "Project rule",
                "Another prose explanation.",
                "theorem project_rule : True := by trivial\n",
            ),
        )

    def test_unchanged_selection_has_pinned_basis(self):
        receipt = capture_project_model_attempt_inputs(self._declarations())

        self.assertEqual(
            receipt.input_basis(),
            {
                "build_type": "project_model",
                "selected_atoms": [
                    {"atom_id": "AN-PC-1000", "version": 1},
                    {"atom_id": "AN-PC-1001", "version": 3},
                ],
                "selected_formal_blocks": [
                    {
                        "atom_id": "AN-PC-1000",
                        "block_type": "Formal Declaration",
                        "bytes": "def project_axiom := True\n",
                    },
                    {
                        "atom_id": "AN-PC-1001",
                        "block_type": "Formal Declaration",
                        "bytes": "theorem project_rule : True := by trivial\n",
                    },
                ],
                "formal_source_hash": "b8b258fe11b6a2b7d2c7de9cd96ee28add50fec75d9478ef06e0ad34c3295446",
            },
        )

    def test_revision_only_change_updates_pin_but_preserves_formal_hash(self):
        original = capture_project_model_attempt_inputs(self._declarations())
        revised = capture_project_model_attempt_inputs(
            self._declarations(first_ref="AN-PC-1000@2")
        )

        self.assertNotEqual(revised.selected_atoms, original.selected_atoms)
        self.assertEqual(revised.formal_source_hash, original.formal_source_hash)

    def test_changed_formal_bytes_change_formal_hash(self):
        original = capture_project_model_attempt_inputs(self._declarations())
        changed = capture_project_model_attempt_inputs(
            self._declarations(first_formal="def project_axiom := False\n")
        )

        self.assertNotEqual(changed.formal_source_hash, original.formal_source_hash)

    def test_source_order_is_part_of_the_hash(self):
        declarations = self._declarations()
        original = capture_project_model_attempt_inputs(declarations)
        reversed_basis = capture_project_model_attempt_inputs(declarations[::-1])

        self.assertNotEqual(reversed_basis.formal_source_hash, original.formal_source_hash)

    def test_missing_formal_block_fails_before_compilation(self):
        with self.assertRaisesRegex(
            ValueError, "Project Model Formal Declaration is missing"
        ):
            capture_project_model_attempt_inputs(
                self._declarations(first_formal="")
            )


if __name__ == "__main__":
    unittest.main()
