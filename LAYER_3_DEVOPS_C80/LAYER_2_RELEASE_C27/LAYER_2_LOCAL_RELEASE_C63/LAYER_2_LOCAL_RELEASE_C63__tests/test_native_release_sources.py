"""Select active native Methodology Specs for Local Release."""

from hashlib import sha256
from pathlib import Path
import tempfile
from unittest.mock import NonCallableMock

from . import _native_sources_admission as admission
from ._native_sources_admission import NativeSourcesAdmission
import unittest

from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    LocalReleaseError,
    _native_release_sources,
)


class NativeReleaseSourcesTests(NativeSourcesAdmission, unittest.TestCase):
    def setUp(self):
        self.root = Path(
            self.enterContext(tempfile.TemporaryDirectory())
        ).resolve()
        self.control = self.root / ".anechoic_fixture"
        self.ontology = self.control / "LAYER_1_META_ONTOLOGY_C9"
        manifest = self.control / "manifest.md"
        manifest.parent.mkdir()
        manifest.write_bytes(b"manifest")
        self.selection = NonCallableMock(
            spec_set=[
                "root",
                "control_root",
                "manifest_path",
                "manifest_sha256",
                "project_prefix",
                "parameters",
            ],
            root=self.root,
            control_root=self.control,
            manifest_path=manifest,
            manifest_sha256=sha256(b"manifest").hexdigest(),
            project_prefix="AN",
            parameters=None,
        )
        self.source = self.ontology / "__DES/__DOM/AN-S-1-DOM--current.md"
        self.carrier(self.source)

    def carrier(
        self,
        path,
        *,
        atom_id="AN-S-1",
        status="active",
        version=2,
        component="C9",
        template="",
    ):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"""---
atom_family: SPEC
atom_id: {atom_id}
container:
  component: {component}
tier: 1
context:
  lens: DES/DOM
  template: {template}
state:
  status: {status}
  version: {version}
  updated_at: '2026-11-21T00:00:00Z'
---
## Summary

Native Spec.
""")

    def test_uses_native_paths_and_includes_specs_without_migration_entries(
        self,
    ):
        new = self.ontology / "AN-S-7-SPEC--new.md"
        self.carrier(new, atom_id="AN-S-7")
        for directory in (
            "_PMETA",
            "002_PROJECT_CONFIG",
            "__TKT",
            "000_ANECHOIC_framework",
            "UNRELATED_C10",
        ):
            self.carrier(self.control / directory / self.source.name)
        self.carrier(
            self.ontology / "000_draft/AN-S-1@3-draft-DOM--current.md",
            status="draft",
            version=3,
        )
        self.carrier(
            self.ontology / "099_archived/AN-S-2@1-DOM--retired.md",
            atom_id="AN-S-2",
            status="archived",
            version=1,
        )
        for directory in ("01_draft", "02_ready", "09_archived"):
            self.carrier(self.ontology / directory / "AN-S-1-DOM--excluded.md")
        self.carrier(
            self.ontology / "AN-S-8-SPEC--retired.md",
            atom_id="AN-S-8",
            status="retired",
        )
        self.assertEqual(
            {p.relative_to(self.control): p for p in (self.source, new)},
            _native_release_sources(self.selection),
        )

    def test_resolves_nested_components_and_keeps_delivery_names(self):
        parent = self.control / "ONTOLOGY_SCORE_C82"
        parent.mkdir()
        self.ontology.rename(parent / "CONTINUANT_PITCHFORK_C9")
        self.source = (
            parent
            / "CONTINUANT_PITCHFORK_C9/__DES/__DOM/AN-S-1-DOM--current.md"
        )
        c58 = parent / "OCCURRENT_METRONOME_C58"
        c58.mkdir()
        selected = _native_release_sources(self.selection)
        self.assertEqual(
            {
                Path(
                    "LAYER_1_META_ONTOLOGY_C9/__DES/__DOM/AN-S-1-DOM--current."
                    "md"
                ): self.source
            },
            selected,
        )
        method = c58 / "AN-S-2-SPEC--method.md"
        self.carrier(method, atom_id="AN-S-2", component="C58")
        self.assertEqual(
            method,
            _native_release_sources(self.selection)[
                Path("LAYER_2_META_METHODOLOGY_C58") / method.name
            ],
        )

    def test_rejects_ambiguous_component_sources(self):
        self.carrier(
            self.control / "PARENT_C82/OTHER_C9/AN-S-2-SPEC--other.md",
            atom_id="AN-S-2",
        )
        with self.assertRaisesRegex(
            LocalReleaseError, "Multiple delivery source Components for C9"
        ):
            _native_release_sources(self.selection)

    def _methodology_paths(self):
        c58 = self.control / "LAYER_2_META_METHODOLOGY_C58"
        c72 = self.control / "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72"
        paths = [
            (c58 / "__DES/AN-S-20-DES--method.md", "AN-S-20", "C58"),
            (self.control / "AN-S-21-SPEC--axiom.md", "AN-S-21", "C00"),
            (
                self.control / "_QA/AN-S-22-QA--project-goal-guidance.md",
                "AN-S-22",
                "C00",
            ),
            (
                self.control
                / "01_TIER_1_ARCHITECTURE/AN-S-29-SPEC--architecture.md",
                "AN-S-29",
                "C00",
            ),
            (
                self.control / "_DES/DOM/AN-S-30-DOM--design.md",
                "AN-S-30",
                "C00",
            ),
            (
                self.control / "_CUSTOM/AN-S-31-CUSTOM--custom.md",
                "AN-S-31",
                "C00",
            ),
            (
                c72 / "__DEVOPS/AN-S-23-DEVOPS--environment.md",
                "AN-S-23",
                "C72",
            ),
        ]
        return c58, c72, paths

    def _excluded_methodology_specs(self, c58, c72):
        self.carrier(
            self.control / "AN-S-24-SPEC-PROJECT_CONTRACT--exclude.md",
            atom_id="AN-S-24",
            component="C00",
            template="project_contract",
        )
        self.carrier(
            self.control / "__QA/AN-S-28-SPEC--objective.md",
            atom_id="AN-S-28",
            component="C00",
            template="project_goal",
        )
        self.carrier(
            self.control / "__QA/AN-S-25-QA--other-component.md",
            atom_id="AN-S-25",
            component="C9",
        )
        self.carrier(
            c72 / "AN-S-26-SPEC--other-component.md",
            atom_id="AN-S-26",
            component="C00",
        )
        self.carrier(
            c58 / "01_draft/AN-S-27-SPEC--draft.md",
            atom_id="AN-S-27",
            component="C58",
        )

    def test_selects_methodology_and_environment_owned_active_specs(self):
        c58, c72, paths = self._methodology_paths()
        for path, atom_id, component in paths:
            self.carrier(path, atom_id=atom_id, component=component)
        self._excluded_methodology_specs(c58, c72)
        selected = _native_release_sources(self.selection)
        self.assertEqual(
            {self.source, *(path for path, _, _ in paths)},
            set(selected.values()),
        )
        self.assertIn(
            Path(
                "LAYER_2_META_METHODOLOGY_C58/_QA/AN-S-22-QA--project-goal-"
                "guidance.md"
            ),
            selected,
        )
        self.assertIn(
            Path(
                "LAYER_2_META_METHODOLOGY_C58/__DEVOPS/AN-S-23-DEVOPS--"
                "environment.md"
            ),
            selected,
        )


_component_test = getattr(
    admission,
    "test_component_resolution_excludes_non_component_parents_"
    "and_rejects_links",
)
setattr(NativeReleaseSourcesTests, _component_test.__name__, _component_test)


if __name__ == "__main__":
    unittest.main()
