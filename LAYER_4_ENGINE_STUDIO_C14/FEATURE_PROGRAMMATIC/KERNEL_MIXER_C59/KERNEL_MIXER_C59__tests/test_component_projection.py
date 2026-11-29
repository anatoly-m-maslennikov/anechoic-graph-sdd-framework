"""Check Component Manifest projection across the tier migration."""

from pathlib import Path
from unittest import TestCase

import duckdb

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_TOOLS__shared import (
    NativeProjectSelection,
)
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
PROJECT_MANIFEST = """## Formal Manifest

```python
from anechoic.model import ComponentManifest
ComponentManifest(name='Project', prefix='AN', lens_whitelist=['SPEC'])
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
                "lens": "SPEC",
                "container": {"component": "C1"},
            }
        },
        "content_markdown": body,
        "_exact_ref": "AN-S-3@1",
        "source_path": "manifest.md",
    }


def _root_fixture():
    row = {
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
        "_exact_ref": "AN-S-1@1",
        "source_path": "AN-S-1-PROJECT_MANIFEST--declare.md",
        "_source_sha256": "digest",
    }
    root = Path("/project")
    control = Path("_anechoic_project")
    selection = NativeProjectSelection(
        root=root,
        control_root=root / control,
        control_relative=control,
        instance_id="a" * 64,
        project_prefix="AN",
        manifest_path=root / row["source_path"],
        manifest_ref=row["_exact_ref"],
        manifest_sha256=row["_source_sha256"],
        project_name="Project",
    )
    return row, selection


class ComponentProjectionTests(TestCase):
    def setUp(self):
        self.connection = duckdb.connect(":memory:")
        self.addCleanup(self.connection.close)

    def test_tier_one_identity_only_and_purpose(self):
        connection = self.connection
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

    def test_legacy_tiers_require_formal_manifest(self):
        connection = self.connection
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
        _write_components(connection, [_component_row(4, IDENTITY)])
        self.assertEqual(
            0,
            connection.execute("SELECT count(*) FROM components").fetchone()[
                0
            ],
        )

    def test_tier_one_contract_presence(self):
        connection = self.connection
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

    def test_selected_root_manifest_and_purpose(self):
        connection = self.connection
        row, selection = _root_fixture()
        for purpose in ("", "## Purpose\n\nServe the project.\n\n"):
            row["content_markdown"] = purpose + PROJECT_MANIFEST
            _write_components(connection, [row], selection)
            result = connection.execute(
                "SELECT component_id, name, parent_component_id, layer, "
                "lens_whitelist, boundaries, manifest_ref, purpose_refs "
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
