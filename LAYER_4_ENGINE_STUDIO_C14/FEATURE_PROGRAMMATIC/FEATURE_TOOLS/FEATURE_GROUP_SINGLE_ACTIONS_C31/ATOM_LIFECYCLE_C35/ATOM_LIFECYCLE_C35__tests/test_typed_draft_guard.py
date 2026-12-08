"""Check the Draft guard for an unscoped typed Model Property."""

import unittest

from ..drafts.native_draft_guards import _validate_c9_typed_manifest


class TypedDraftGuardTests(unittest.TestCase):
    def test_unscoped_property_accepts_cardinality_and_refuses_classification(
        self,
    ):
        header = {
            "identity": {"atom_id": "AN-S-2"},
            "context": {
                "container": {"component": "C9"},
                "viewpoint": "SPEC",
                "template": "manifest_property",
            },
        }
        body = (
            "## Formal Manifest\n\n```python anechoic-edsl\n"
            "from anechoic.model import Atom, Property\n"
            "class AtomRelations(Property):\n    name = 'Relations'\n"
            "    bearer = Atom.Header\n    value_cardinality = 0\n```\n"
        )
        _validate_c9_typed_manifest(header, body)
        invalid = body.replace(
            "    bearer = Atom.Header\n",
            "    bearer = Atom.Header\n    classification = True\n",
        )
        with self.assertRaisesRegex(ValueError, "Invalid typed Model scope"):
            _validate_c9_typed_manifest(header, invalid)
