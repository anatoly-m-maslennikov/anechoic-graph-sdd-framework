"""Test native binding and legacy discovery."""

from datetime import datetime
from pathlib import Path
import sys
from unittest.mock import patch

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
    resolve_native_project,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import ProjectSelectionError  # fmt: skip
# fmt: on


class SelectionCases1:
    def test_root_manifest_requires_safe_existing_control(self):
        legacy = self.carrier()
        legacy.rename(self.root / legacy.name)
        self.native.rmdir()
        with self.assertRaises(ProjectSelectionError):
            self.select()

    def test_canonical_manifest_header(self):
        path = self.carrier()
        text = path.read_text()
        _, header, body = text.split("---", 2)
        metadata = yaml.safe_load(header)
        metadata["atom_family"] = "SPEC"
        metadata["atom_id"] = metadata.pop("identity")["atom_id"]
        metadata["structure"] = {
            "container": metadata["context"].pop("container"),
            "tier": metadata["context"].pop("tier"),
        }
        path.write_text(f"---\n{yaml.safe_dump(metadata)}---{body}")
        self.assertEqual("AN-S-001@3", self.select().manifest_ref)

    def test_refuses_missing_and_ambiguous_active_manifest(self):
        self.carrier(status="draft")
        with self.assertRaisesRegex(
            ProjectSelectionError, "Expected one Active"
        ):
            self.select()
        self.carrier()
        self.carrier(
            "AN-S-002-PROJECT_MANIFEST--declare-anechoic.md",
            atom_id="AN-S-002",
        )
        with self.assertRaisesRegex(
            ProjectSelectionError, "Expected one Active"
        ):
            self.select()

    def test_passes_authored_state_to_strict_model(self):
        path = self.carrier()
        header = path.read_text()

        def check(fields, component_id):
            fields = dict(fields)
            self.assertEqual("active", fields.pop("status"))
            self.assertEqual(
                datetime.fromisoformat("2026-11-19T00:00:00Z"),
                fields.pop("updated_at"),
            )
            return validate_manifest(fields, component_id)

        def select():
            return resolve_native_project(
                self.root,
                self.native.name,
                validate_manifest=check,
                require_atom_state=True,
            )

        select()
        timestamp_line = next(
            line
            for line in header.splitlines(keepends=True)
            if line.startswith("  updated_at:")
        )
        for bad in ("", "  updated_at: invalid\n"):
            path.write_text(header.replace(timestamp_line, bad))
            with self.assertRaises(ProjectSelectionError):
                select()

    def test_old_spec_directory_is_ignored_and_never_walked(self):
        self.carrier("SPEC/AN-S-001-PROJECT_MANIFEST--declare-anechoic.md")
        with self.assertRaisesRegex(
            ProjectSelectionError, "Expected one Active"
        ):
            self.select()
        self.carrier()
        (self.native / "SPEC" / "unreadable-link").symlink_to(
            self.root / "missing"
        )
        self.assertEqual(
            self.native / "AN-S-001-PROJECT_MANIFEST--declare-anechoic.md",
            self.select().manifest_path,
        )

    def test_refuses_manifest_added_during_native_validation(self):
        self.carrier()

        def add_manifest(fields, component):
            self.carrier(
                "AN-S-002-PROJECT_MANIFEST--declare-anechoic.md",
                atom_id="AN-S-002",
            )
            return validate_manifest(fields, component)

        with self.assertRaisesRegex(
            ProjectSelectionError, "changed during selection"
        ):
            resolve_native_project(
                self.root, self.native.name, validate_manifest=add_manifest
            )

    def test_direct_root_inventory_is_bounded(self):
        self.carrier()
        (self.native / "one").touch()
        (self.native / "two").touch()
        from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30 \
            .ADAPTERS_C30__shared import CEILINGS  # fmt: skip

        with (
            patch.dict(CEILINGS, {"max_candidates": 2}),
            self.assertRaises(ProjectSelectionError),
        ):
            self.select()
