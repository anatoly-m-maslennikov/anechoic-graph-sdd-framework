"""Check Component Manifest projection across the tier migration."""

from unittest import TestCase

import duckdb

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.native_projection import (
    _write_components,
)


IDENTITY = """## Component Identity

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest
declare_entity(entity_name='Component Manifest', instance=ComponentManifest(
    component_id='C3', name='Example'))
```
"""


def _component_row(tier, body):
    return {
        "status_group": "Current",
        "tier": tier,
        "id": "AN-S-3",
        "header_json": {
            "context": {
                "template": "component_manifest",
                "viewpoint": "SPEC",
                "container": {"component": "C1"},
            }
        },
        "content_markdown": body,
        "_exact_ref": "AN-S-3@1",
        "source_path": "manifest.md",
    }


def _root_row(body):
    return {
        "status_group": "Current",
        "tier": -1,
        "id": "AN-S-1",
        "header_json": {
            "identity": {"atom_id": "AN-S-1"},
            "context": {
                "container": {"component": "C00"},
                "tier": -1,
                "template": "project_manifest",
            },
            "state": {"status": "active", "version": 1},
        },
        "content_markdown": body,
        "_exact_ref": "AN-S-1@1",
        "source_path": "AN-S-1-PROJECT_MANIFEST--declare.md",
        "_source_sha256": "digest",
    }


class ComponentProjectionTests(TestCase):
    def test_order_number_projects_to_existing_layer_column(self):
        connection = duckdb.connect(":memory:")
        self.addCleanup(connection.close)
        cases = (({"ordered": True, "number": 3}, 3), ({"ordered": False}, None))
        for order, layer in cases:
            with self.subTest(order=order):
                body = IDENTITY.replace("name='Example'", f"name='Example', order={order!r}")
                _write_components(connection, [_component_row(1, body)])
                self.assertEqual(connection.execute("SELECT layer FROM components").fetchall(),
                                 [(layer,)])

    def test_formal_parent_is_sufficient_and_agrees_with_the_carrier(self):
        connection = duckdb.connect(":memory:")
        self.addCleanup(connection.close)
        body = IDENTITY.replace("component_id='C3',", "component_id='C3', parent='C2',")
        row = _component_row(1, body)
        container = row["header_json"]["context"]["container"]

        for owner, expected in ((None, [("C2",)]), ("C2", [("C2",)]), ("C1", [])):
            with self.subTest(owner=owner):
                container["component"] = owner
                _write_components(connection, [row])
                self.assertEqual(
                    connection.execute("SELECT parent_component_id FROM components").fetchall(),
                    expected,
                )

    def test_tier_one_identity_only_and_purpose(self):
        connection = duckdb.connect(":memory:")
        self.addCleanup(connection.close)

        _write_components(connection, [_component_row(1, IDENTITY)])
        self.assertEqual(
            [("C3", None, [])],
            connection.execute(
                "SELECT component_id, boundaries, purpose_refs FROM components"
            ).fetchall(),
        )
        _write_components(
            connection,
            [
                _component_row(
                    1, "## Purpose\n\nProvide a service.\n\n" + IDENTITY
                )
            ],
        )
        self.assertEqual(
            [(["AN-S-3@1"],)],
            connection.execute(
                "SELECT purpose_refs FROM components"
            ).fetchall(),
        )
        legacy = IDENTITY.replace(
            "## Component Identity", "## Formal manifest"
        )
        for tier in (0, 4):
            _write_components(connection, [_component_row(tier, legacy)])
            self.assertEqual(
                [("C3",)],
                connection.execute(
                    "SELECT component_id FROM components"
                ).fetchall(),
            )
        self._assert_contract_projection(connection)

    def _assert_contract_projection(self, connection):
        _write_components(
            connection,
            [
                _component_row(
                    1, IDENTITY + "\n## Component Contract\n\nGuarantee.\n"
                )
            ],
        )
        self.assertTrue(
            connection.execute(
                "SELECT has_contract FROM components"
            ).fetchone()[0]
        )
        _write_components(connection, [_component_row(1, IDENTITY)])
        self.assertFalse(
            connection.execute(
                "SELECT has_contract FROM components"
            ).fetchone()[0]
        )
        _write_components(connection, [_component_row(4, IDENTITY)])
        self.assertEqual(
            0,
            connection.execute("SELECT count(*) FROM components").fetchone()[
                0
            ],
        )

    def test_selected_root_manifest_and_purpose(self):
        from pathlib import Path
        from unittest.mock import NonCallableMock

        connection = duckdb.connect(":memory:")
        self.addCleanup(connection.close)
        body = """## Formal Manifest

```python
from anechoic.model import ComponentManifest
ComponentManifest(name='Project', prefix='AN', viewpoint_whitelist=['SPEC'])
```
"""
        row = _root_row(body)
        selection = NonCallableMock(
            root=Path("/project"),
            manifest_path=Path("/project") / row["source_path"],
            manifest_ref=row["_exact_ref"],
            manifest_sha256="digest",
            project_name="Project",
        )
        for purpose in ("", "## Purpose\n\nServe the project.\n\n"):
            row["content_markdown"] = purpose + body
            _write_components(connection, [row], selection)
            result = connection.execute(
                "SELECT component_id, name, parent_component_id, layer, "
                "viewpoint_whitelist, boundaries, manifest_ref, purpose_refs "
                "FROM components"
            ).fetchall()
            self.assertEqual(
                result,
                [
                    (
                        "C00",
                        "Project",
                        None,
                        None,
                        ["SPEC"],
                        None,
                        "AN-S-1@1",
                        ["AN-S-1@1"] if purpose else [],
                    )
                ],
            )
