"""Check legacy Formal Claim compilation across the Kernel boundary."""

from unittest import TestCase

from ..content_schema import declaration_statements


class FormalClaimProcessTests(TestCase):
    def test_preserves_a_typed_model_binding_after_a_refused_request(self):
        body = """## Claim

### Formal Claim

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import NamedSelection

declare_entity(
    entity_name="Named Selection",
    relation_name="IS_PROPERTY_OF",
    base_path="Projection.Source",
    value_format=NamedSelection,
    value_cardinality=1,
)
```
"""
        row = {
            "ref": "AN-S-9000",
            "role": "Requirement",
            "form": "Declaration",
            "status_group": "Current",
            "_content_bytes": body.encode(),
        }
        with self.assertRaisesRegex(
            ValueError,
            "missing or ambiguous Model class binding: NamedSelection",
        ):
            declaration_statements(row)
        row["_model_class_bindings"] = {
            "NamedSelection": {"Named Selection"},
        }
        statements = declaration_statements(row)
        self.assertTrue(
            any("[Named Selection//]" in text for text, _ in statements)
        )
        self.assertEqual(
            {"AN-S-9000"}, {source.reference for _, source in statements}
        )
