"""Generated relation metadata uses the runtime declaration compiler."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.FEATURE_IWE_CONSOLE_BACKEND__shared import (  # noqa: E402
    load_registry_asset,
    registry_asset,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__shared import (  # noqa: E402
    compile_registry,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__shared import (  # noqa: E402
    compile_relation_registry,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__shared import (  # noqa: E402
    relation_registry_module as compiler,
)


def declaration(reference: str, name: str, body: str = "") -> dict:
    return {
        "source_path": f"declarations/{reference}.md",
        "status_group": "Current",
        "id": reference,
        "ref": reference,
        "version": 1,
        "status": "Active",
        "current_scope_unit": None,
        "claim_target_scope_unit": None,
        "role": "Requirement",
        "form": "Relation Declaration",
        "tier": 1,
        "updated_at": None,
        "header_json": {
            "subjects": {"active": f"CFEL <+ Relation//{name}"},
            "relations": {},
        },
        "_content_bytes": (
            "## Claim\n### Formal Claim\n```python\n"
            f'subject_path(address="Relation//{name}")\n{body}\n```\n'
        ).encode("utf-8"),
        "content_properties_json": [],
        "relation_edges_json": [],
        "hash": None,
    }


class GeneratedRelationRegistryTests(unittest.TestCase):
    def test_only_literal_formal_claim_input_registers(self) -> None:
        row = declaration("CA-R-1", "HEADER_ONLY")
        row["_content_bytes"] = b"""## Claim
### Prose Claim
subject_path(address="Relation//PROSE")
```python
subject_path(address="Relation//EXAMPLE")
```
### Formal Claim
```python
# subject_path(address="Relation//COMMENT")
classify(address="Relation//REAL", axis="Derivation", value="Direct", notation="relation")
relation(source="Relation//ALIAS", name="IS_INVERSE_ALIAS_FOR", target="Relation//CANONICAL")
subject_path(address="Relation//QUOTED")
set_value(address="Relation//QUOTED.Description", value="text # Relation//FAKE; still text")
```
```CFEL
Relation//RETIRED ((HAS_CLASSIFICATION)) Derivation == Direct;
```
## Details
```python
subject_path(address="Relation//DETAIL")
```
"""
        registry = compile_relation_registry([row])
        self.assertEqual({"REAL", "CANONICAL", "QUOTED"}, set(registry.names))
        self.assertEqual({"ALIAS": "CANONICAL"}, registry.aliases)

    def test_duplicate_reference_uses_first_formal_claim(self) -> None:
        first = declaration("CA-R-1", "FIRST")
        second = declaration("CA-R-1", "SECOND")
        second["source_path"] = "other.md"
        self.assertEqual(
            {"FIRST"}, set(compile_relation_registry([first, second]).names)
        )

    def test_instance_scoped_inverse_metadata_is_warned_and_skipped(
        self,
    ) -> None:
        from contextlib import redirect_stderr
        from io import StringIO

        row = declaration(
            "CA-R-1",
            "DIRECT",
            (
                '# instances\nrelation(source="Relation//DIRECT", '
                'name="HAS_INVERSE", target="Relation//INVERSE")'
            ),
        )
        errors = StringIO()
        with redirect_stderr(errors):
            registry = compile_relation_registry([row])
        self.assertEqual({"DIRECT"}, set(registry.names))
        self.assertEqual({}, registry.inverse)
        self.assertIn(
            "unsupported Python relation metadata", errors.getvalue()
        )

    def test_asset_is_deterministic_and_pins_literal_declaration_inputs(
        self,
    ) -> None:
        direct = declaration(
            "CA-R-1",
            "IS_CONTAINED_BY",
            (
                'relation(source="Relation//IS_CONTAINED_BY", '
                'name="HAS_INVERSE", target="Relation//CONTAINS")'
            ),
        )
        inverse = declaration(
            "CA-R-2",
            "CONTAINS",
            (
                'relation(source="Relation//CONTAINS", name="HAS_INVERSE", '
                'target="Relation//IS_CONTAINED_BY", reverse=True)'
            ),
        )

        first = registry_asset([direct, inverse])
        self.assertEqual(first, registry_asset([direct, inverse]))
        payload = json.loads(first)
        self.assertEqual(1, payload["schema_version"])
        self.assertEqual(
            ["CONTAINS", "IS_CONTAINED_BY"], payload["registered_names"]
        )
        self.assertEqual(
            [{"direct": "IS_CONTAINED_BY", "inverse": "CONTAINS"}],
            payload["inverse_bindings"],
        )
        self.assertEqual(
            ["CA-R-1", "CA-R-2"],
            [source["atom_id"] for source in payload["sources"]],
        )
        self.assertEqual(64, len(payload["input_digest"]))

    def test_invalid_declaration_identity_is_omitted_before_asset_pinning(
        self,
    ) -> None:
        valid = declaration("CA-R-1", "DIRECT")
        invalid = declaration("CA-R-2", "INVERSE")
        invalid["id"] = None
        invalid["version"] = True

        registry = compile_relation_registry([valid, invalid])
        payload = json.loads(registry_asset([valid, invalid]))
        self.assertEqual({"DIRECT"}, set(registry.names))
        self.assertEqual(
            ["CA-R-1"], [source["atom_id"] for source in payload["sources"]]
        )
        self.assertTrue(
            all(
                type(source["version"]) is int and source["version"] > 0
                for source in payload["sources"]
            )
        )
        staged = compile_registry([valid])
        staged.declaration_rows[0]["version"] = True
        with self.assertRaisesRegex(ValueError, "positive integer Version"):
            registry_asset([valid], staged)

    def test_delivered_asset_loads_without_source_comparison(self) -> None:
        direct = declaration("CA-R-1", "DIRECT")
        compiled = compile_registry([direct])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "canonical_relation_registry.json"
            path.write_bytes(registry_asset([direct], compiled))
            delivered = load_registry_asset(path)
            self.assertIsNotNone(delivered)
            self.assertIsNot(delivered, compiled.registry)
            self.assertEqual(compiled.registry.names, delivered.names)

            path.write_text(path.read_text().replace("DIRECT", "TAMPERED"))
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                load_registry_asset(path)

    def test_asset_source_pins_reuse_the_existing_compilation(self) -> None:
        rows = [
            declaration("CA-R-1", "DIRECT"),
            declaration("CA-R-2", "OTHER"),
        ]
        original = compiler.registry_contribution
        with patch.object(
            compiler, "registry_contribution", wraps=original
        ) as contribution:
            compiled = compile_registry(rows)
            registry_asset(rows, compiled)
        self.assertEqual(len(rows), contribution.call_count)


if __name__ == "__main__":
    unittest.main()
