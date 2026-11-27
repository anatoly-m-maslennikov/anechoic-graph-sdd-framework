"""Test native binding and legacy discovery."""

import ast
from hashlib import sha256
from pathlib import Path
import sys
import tempfile
import unittest

import yaml

sys.path.insert(0, str((TOOLS := Path(__file__).resolve().parents[1]).parent))
sys.path.insert(0, str(TOOLS))

# fmt: off
from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.FEATURE_PROJECT_TOOLS__tests \
    .FEATURE_PROJECT_TOOLS__tests__shared import (  # noqa: E402  # fmt: skip
    validate_manifest,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_TOOLS__shared \
    import (  # noqa: E402  # fmt: skip
    discover_native_project,
    resolve_native_project,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_TOOLS__shared \
    import (  # noqa: E402  # fmt: skip
    resolve_project,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import ProjectSelectionError  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.FEATURE_PROJECT_TOOLS__tests \
    .FEATURE_PROJECT_TOOLS__tests__shared \
    import write_scope_unit_declarations  # fmt: skip
# fmt: on


from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_TOOLS__tests \
    ._native_project_selection_cases_1 import SelectionCases1  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_TOOLS__tests \
    ._native_project_selection_cases_2 import SelectionCases2  # fmt: skip


def _carrier_header(atom_id, component, tier, status):
    return {
        "identity": {"atom_id": atom_id},
        "context": {
            "container": {"component": component},
            "tier": tier,
            "template": "project_manifest",
        },
        "state": {
            "status": status,
            "version": 3,
            "updated_at": "2026-11-19T00:00:00Z",
        },
    }


class ManifestReaderBoundaryTests(unittest.TestCase):
    def test_reader_imports_only_standard_library_and_c30(self):
        path = TOOLS / "ADAPTERS_C30" / "project_manifest__pub.py"
        imports = [
            node
            for node in ast.walk(ast.parse(path.read_text()))
            if isinstance(node, (ast.Import, ast.ImportFrom))
        ]
        for node in imports:
            if isinstance(node, ast.ImportFrom):
                self.assertTrue(
                    node.level == 1 or node.module in {"datetime", "pathlib"}
                )
            else:
                self.assertEqual([alias.name for alias in node.names], ["re"])


class NativeProjectSelectionTests(
    SelectionCases1, SelectionCases2, unittest.TestCase
):
    def setUp(self):
        self.root = Path(
            self.enterContext(tempfile.TemporaryDirectory())
        ).resolve()
        self.native = self.root / ".anechoic_anechoic"
        self.native.mkdir()

    def carrier(
        self,
        relative="AN-S-001-PROJECT_MANIFEST--declare-anechoic.md",
        *,
        atom_id="AN-S-001",
        name="Anechoic",
        prefix="AN",
        status="active",
        tier=-1,
        component="C0",
        lens_whitelist=None,
        parameters=None,
    ):
        path = self.native / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        header = _carrier_header(atom_id, component, tier, status)
        claim_lenses = (
            f", lens_whitelist={lens_whitelist!r}"
            if lens_whitelist is not None
            else ""
        )
        claim_parameters = (
            "" if parameters is None else f", parameters={parameters!r}"
        )
        path.write_text(
            f"---\n{yaml.safe_dump(header)}---\n\n"
            "## Summary\n\nDeclare Anechoic\n\n"
            "## Claim\n\n### Formal Claim\n\n```python\n"
            "from anechoic.formal_claims import declare_entity\n"
            "from anechoic.model import ProjectManifest\n"
            "declare_entity(entity_name='Project Manifest', "
            f"instance=ProjectManifest(name={name!r}, "
            f"prefix={prefix!r}{claim_lenses}{claim_parameters}))\n```\n",
            encoding="utf-8",
        )
        return path

    def select(self):
        return resolve_native_project(
            self.root, self.native.name, validate_manifest=validate_manifest
        )

    def test_explicit_binding_pins_manifest_during_legacy_coexistence(
        self,
    ):
        legacy = self.root / ".anechoic_legacy"
        legacy.mkdir()
        (legacy / "anechoic_project_settings.toml").write_text(
            '[project]\nname="legacy"\nkey="legacy"\n'
            'repository_slug="legacy"\n'
            '[paths]\ncontrol_root=".anechoic_legacy"\n'
            '[artifacts.identity]\nproject_prefix="CA"\n',
            encoding="utf-8",
        )
        write_scope_unit_declarations(self.root, control_root=legacy)
        active = self.carrier()
        for area in (
            "_PMETA",
            "__TKT",
            "draft",
            "archived",
            "archive",
            "SPEC/subsection",
        ):
            self.carrier(f"{area}/{active.name}")
        native = self.select()
        self.assertEqual(
            ("Anechoic", "AN", self.native),
            (native.project_name, native.project_prefix, native.control_root),
        )
        self.assertEqual(
            (active, "AN-S-001@3", sha256(active.read_bytes()).hexdigest()),
            (
                native.manifest_path,
                native.manifest_ref,
                native.manifest_sha256,
            ),
        )
        legacy_default = resolve_project(self.root)
        self.assertEqual(legacy, legacy_default.control_root)
        self.assertNotEqual(legacy_default.instance_id, native.instance_id)
        self.assertFalse((self.root / ".anechoic_runtime").exists())

    def test_root_manifest_takes_precedence_and_discovery_infers_control(self):
        legacy = self.carrier()
        root_manifest = legacy.rename(self.root / legacy.name)
        self.carrier(name="Other")
        (self.root / "README.md").write_text("unrelated content")
        selected = self.select()
        self.assertEqual(root_manifest, selected.manifest_path)
        self.assertEqual(
            root_manifest,
            discover_native_project(
                self.root, manifest_validator=lambda: validate_manifest
            ).manifest_path,
        )

    def test_root_component_manifest_preserves_project_fields(self):
        path = self.carrier()
        root_manifest = path.rename(self.root / path.name)
        header = root_manifest.read_text().split("## Claim", 1)[0]
        root_manifest.write_text(
            header + "## Formal Manifest\n\n```python anechoic-edsl\n"
            "from anechoic.model import ComponentManifest\n"
            "ComponentManifest(name='Anechoic', prefix='AN', "
            "lens_whitelist=['SPEC'], parameters={"
            "'root': {'prefix': 'dot'}, "
            "'project_mcp': {'inline_result_limit_kib': 8}, "
            "'runtime': {'journal.storage': 'duckdb', "
            "'duck_db.storage': 'disk'}})\n```\n",
            encoding="utf-8",
        )
        selected = self.select()
        self.assertEqual(root_manifest, selected.manifest_path)
        self.assertEqual("Anechoic", selected.project_name)
        self.assertEqual("AN", selected.project_prefix)
        self.assertEqual(
            {
                "journal": {"storage": "duckdb"},
                "iwe_console": {
                    "storage": "disk",
                    "inline_result_limit_kib": 8,
                },
            },
            selected.parameters["runtime"],
        )
        self.assertEqual(
            {"prefix": "dot"}, selected.parameters["project"]["root"]
        )

    def test_project_selection_rejects_unsafe_tier_one_folder(self):
        for path in (
            "../OUTSIDE",
            "01_DRAFT",
            "01_LEVEL/NESTED",
            "01_ARCHITECTURE_C9",
        ):
            with self.subTest(path=path):
                layout = {"0": ".", "1": path, "2+": "_{lens}/{sublenses}"}
                self.carrier(
                    parameters={
                        "project": {
                            "folder_layout": {"active_spec_by_tier": layout}
                        }
                    }
                )
                with self.assertRaisesRegex(
                    ProjectSelectionError, "folder_layout.active_spec_by_tier"
                ):
                    self.select()

    def test_root_candidate_refuses_bad_or_duplicate_and_does_not_fall_back(
        self,
    ):
        legacy = self.carrier()
        root_manifest = self.root / legacy.name
        root_manifest.write_text("---\ninvalid: [\n---\n")
        with self.assertRaises(ProjectSelectionError):
            self.select()
        root_manifest.write_text(
            legacy.read_text().replace("status: active", "status: draft")
        )
        with self.assertRaises(ProjectSelectionError):
            self.select()
        root_manifest.write_text(legacy.read_text())
        second = self.carrier(
            "AN-S-002-PROJECT_MANIFEST--declare-anechoic.md",
            atom_id="AN-S-002",
        )
        second.rename(self.root / second.name)
        with self.assertRaises(ProjectSelectionError):
            self.select()


if __name__ == "__main__":
    unittest.main()
