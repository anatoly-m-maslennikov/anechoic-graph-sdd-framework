"""Exercise native Workflow and status specification binding definitions."""

from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import yaml
from pydantic import ValidationError

TOOLS = Path(__file__).resolve().parents[1]
PROGRAMMATIC = TOOLS.parent
STUDIO = PROGRAMMATIC.parent
sys.path[:0] = [str(TOOLS), str(PROGRAMMATIC)]

# fmt: off
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_TOOLS__shared \
    import (  # noqa: E402
    NativeDefinitionPin,
    NativeWorkflowDefinitionError,
    bind_status_specifications,
)
# fmt: on


# fmt: off
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_TOOLS__tests \
    ._native_workflow_fixture import NativeWorkflowFixture  # noqa: E402
# fmt: on


class NativeWorkflowDefinitionTests(NativeWorkflowFixture, unittest.TestCase):
    def test_pin_preserves_positional_frozen_value_and_safe_errors(self):
        pin = NativeDefinitionPin("AN-P-1@1", "project/fixture.md", "a" * 64)
        self.assertEqual(pin, replace(pin))
        self.assertEqual(hash(pin), hash(replace(pin)))
        with self.assertRaises(ValidationError) as error:
            NativeDefinitionPin("AN-P-1@1", b"private-input", "a" * 64)
        self.assertNotIn("private-input", str(error.exception))

    def test_project_config_workflow_pin(self):
        pin = self._pin(
            "workflow",
            "AN-P-4",
            1,
            relative=(
                f"{self.control}/__PROJECT_CONFIG/AN-P-4-WORKFLOW--fixture.md"
            ),
        )
        self._bind(workflow=pin)()
        pin = self._pin(
            "workflow",
            "AN-C-4",
            1,
            relative=(
                f"{self.control}/__PROJECT_CONFIG/AN-C-4-WORKFLOW--fixture.md"
            ),
        )
        self._bind(workflow=pin)()

    def test_relocated_status_binding_checks_component_and_lens(self):
        rows, pins = self._relocated_status_binding()
        with patch(
            (
                "FEATURE_PROGRAMMATIC.FEATURE_TOOLS.native_workflow_"
                "definition.STA"
                "TUS_SPECIFICATIONS"
            ),
            pins,
        ):
            bind_status_specifications(self.selection, current_rows=rows)()
            rows[0]["source_path"] = rows[0]["source_path"].replace(
                "OCCURRENT_METRONOME_C58", "OTHER_C8"
            )
            with self.assertRaisesRegex(NativeWorkflowDefinitionError, "path"):
                bind_status_specifications(self.selection, current_rows=rows)

    def test_native_status_binding_checks_sources_and_manifest(self):
        rows = self._status_binding()
        check = bind_status_specifications(self.selection, current_rows=rows)
        check()
        for row in rows:
            path = self.root / row["source_path"]
            original = path.read_bytes()
            path.write_bytes(original + b"changed")
            with self.assertRaisesRegex(
                NativeWorkflowDefinitionError, "changed"
            ):
                check()
            row["_source_sha256"] = sha256(path.read_bytes()).hexdigest()
            with self.assertRaisesRegex(
                NativeWorkflowDefinitionError, "body differs"
            ):
                bind_status_specifications(self.selection, current_rows=rows)
            path.write_bytes(original)
            row["_source_sha256"] = sha256(original).hexdigest()
        self.manifest.write_bytes(self.manifest.read_bytes() + b"changed")
        with self.assertRaisesRegex(
            NativeWorkflowDefinitionError, "AN-S-1@1 changed"
        ):
            check()

    def test_native_status_binding_refuses_invalid_inventory_and_header(self):
        rows = self._status_binding()
        for invalid in (rows + rows[:1], rows[1:]):
            with self.assertRaisesRegex(
                NativeWorkflowDefinitionError, "Missing or ambiguous"
            ):
                bind_status_specifications(
                    self.selection, current_rows=invalid
                )
        path = self.root / rows[0]["source_path"]
        header, delimiter, body = path.read_bytes().partition(b"\n---\n")
        metadata = yaml.safe_load(header.removeprefix(b"---\n"))
        metadata["state"]["status"] = "draft"
        path.write_bytes(
            b"---\n"
            + yaml.safe_dump(metadata, sort_keys=False).rstrip().encode()
            + delimiter
            + body
        )
        rows[0]["_source_sha256"] = sha256(path.read_bytes()).hexdigest()
        with self.assertRaisesRegex(
            NativeWorkflowDefinitionError, "Expected active native workflow"
        ):
            bind_status_specifications(self.selection, current_rows=rows)

    def test_exact_active_native_binding_can_be_rechecked(self):
        check = self._bind()
        check()
        check()

    def test_recheck_refuses_changed_bytes_for_each_pin(self):
        check = self._bind()
        for pin in (self.workflow, self.step, self.action):
            with self.subTest(pin=pin.ref_id):
                path = self.root / pin.relative_path
                original = path.read_bytes()
                path.write_bytes(original + b"\n")
                with self.assertRaisesRegex(
                    NativeWorkflowDefinitionError, f"{pin.ref_id} changed"
                ):
                    check()
                path.write_bytes(original)
                check()

    def test_refuses_wrong_tree_and_noncurrent_paths(self):
        for directory in (
            f"{self.control}/SPEC",
            f"{self.control}/_PMETA/draft",
            f"{self.control}/_PMETA/archived",
            ".anechoic_legacy/_PMETA",
        ):
            with self.subTest(directory=directory):
                pin = self._pin(
                    "workflow",
                    "AN-P-1",
                    3,
                    relative=f"{directory}/AN-P-1-WORKFLOW--fixture.md",
                )
                with self.assertRaisesRegex(
                    NativeWorkflowDefinitionError,
                    "Invalid native PROJECT_CONFIG pin",
                ):
                    self._bind(workflow=pin)

    def test_refuses_header_mismatch_even_with_trusted_matching_digest(self):
        for header in (
            {"status": "draft"},
            {"status": "archived"},
            {"header_id": "AN-P-9"},
        ):
            with self.subTest(header=header):
                pin = self._pin("workflow", "AN-P-1", 3, **header)
                with self.assertRaisesRegex(
                    NativeWorkflowDefinitionError,
                    "Expected active native workflow",
                ):
                    self._bind(workflow=pin)
        newer = self._pin("workflow", "AN-P-1", 4)
        with self.assertRaisesRegex(
            NativeWorkflowDefinitionError, "Expected active native workflow"
        ):
            self._bind(workflow=replace(newer, ref_id=self.workflow.ref_id))
        with self.assertRaisesRegex(
            NativeWorkflowDefinitionError, "Expected active native action"
        ):
            self._bind(workflow=newer, steps=(), actions=(self.step,))

    def test_refuses_bad_digest_and_duplicate_binding(self):
        with self.assertRaisesRegex(
            NativeWorkflowDefinitionError, "AN-P-3@1 changed"
        ):
            self._bind(actions=(replace(self.action, sha256="0" * 64),))
        with self.assertRaisesRegex(
            NativeWorkflowDefinitionError, "Duplicate native definition"
        ):
            self._bind(steps=(self.step, self.step))

    def test_recheck_refuses_missing_or_symlinked_source_even_with_same_bytes(
        self,
    ):
        check = self._bind()
        action = self.root / self.action.relative_path
        moved = self.root / ".anechoic_legacy" / action.name
        moved.parent.mkdir()
        action.rename(moved)
        with self.assertRaisesRegex(
            NativeWorkflowDefinitionError, "AN-P-3@1 is unavailable"
        ):
            check()
        action.symlink_to(moved)
        with self.assertRaisesRegex(
            NativeWorkflowDefinitionError, "AN-P-3@1 is unavailable"
        ):
            check()

    def test_project_manifest_is_still_pinned_when_admitting_and_rechecking(
        self,
    ):
        check = self._bind()
        self.manifest.write_bytes(self.manifest.read_bytes() + b"\n")
        for verify in (self._bind, check):
            with self.assertRaisesRegex(
                NativeWorkflowDefinitionError, "AN-S-1@1 changed"
            ):
                verify()


if __name__ == "__main__":
    unittest.main()
