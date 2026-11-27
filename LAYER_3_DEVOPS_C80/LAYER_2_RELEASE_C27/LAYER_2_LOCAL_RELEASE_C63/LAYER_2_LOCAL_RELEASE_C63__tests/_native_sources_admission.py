"""Admission cases shared by native-release source tests."""

from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    LocalReleaseError,
    _native_release_sources,
)


def test_component_resolution_excludes_non_component_parents_and_rejects_links(
    self,
):
    for parent in ("099_archived", "_projection", "arbitrary"):
        self.carrier(
            self.control / parent / "OTHER_C9/AN-S-2-SPEC--ignored.md",
            atom_id="AN-S-2",
        )
    self.assertEqual(
        {self.source},
        set(_native_release_sources(self.selection).values()),
    )
    link = self.control / "PARENT_C82"
    link.symlink_to(self.control / "arbitrary", target_is_directory=True)
    with self.assertRaises(LocalReleaseError):
        _native_release_sources(self.selection)


class NativeSourcesAdmission:
    def test_uses_manifest_tier_one_directory_for_project_specs(self):
        self.selection.parameters = {
            "project": {
                "folder_layout": {
                    "active_spec_by_tier": {
                        "0": ".",
                        "1": "01_PROJECT_DESIGN",
                        "2+": "_{lens}/{sublenses}",
                    }
                }
            }
        }
        selected = self.control / "01_PROJECT_DESIGN/AN-S-2-DES--selected.md"
        default = (
            self.control / "01_TIER_1_ARCHITECTURE/AN-S-3-DES--default.md"
        )
        self.carrier(selected, atom_id="AN-S-2", component="C00")
        self.carrier(default, atom_id="AN-S-3", component="C00")
        self.assertEqual(
            {self.source, selected},
            set(_native_release_sources(self.selection).values()),
        )

    def test_rejects_tier_one_directories_that_are_unsafe_or_reserved(self):
        for name in ("../outside", "01_DRAFT", "01_DESIGN_C72"):
            with self.subTest(name=name):
                self.selection.parameters = {
                    "project": {
                        "folder_layout": {
                            "active_spec_by_tier": {
                                "0": ".",
                                "1": name,
                                "2+": "_{lens}/{sublenses}",
                            }
                        }
                    }
                }
                with self.assertRaisesRegex(
                    LocalReleaseError, "Invalid Tier 1 SPEC folder"
                ):
                    _native_release_sources(self.selection)

    def test_rejects_duplicate_current_identity_in_the_component(self):
        self.carrier(self.ontology / "AN-S-1-DOM--duplicate.md")
        with self.assertRaisesRegex(
            LocalReleaseError, "duplicate Current identity"
        ):
            _native_release_sources(self.selection)

    def test_rejects_linked_carrier_and_linked_component(self):
        other = self.ontology / "AN-S-2-DOM--link.md"
        other.symlink_to(self.source)
        with self.assertRaises(LocalReleaseError):
            _native_release_sources(self.selection)
        other.unlink()
        moved = self.root / "moved"
        self.ontology.rename(moved)
        self.ontology.symlink_to(moved)
        with self.assertRaises(LocalReleaseError):
            _native_release_sources(self.selection)

    def test_rejects_changed_manifest(self):
        self.selection.manifest_path.write_bytes(b"changed")
        with self.assertRaisesRegex(LocalReleaseError, "Manifest changed"):
            _native_release_sources(self.selection)

    def test_rejects_linked_manifest(self):
        manifest = self.selection.manifest_path
        manifest.unlink()
        external = self.root / "manifest.md"
        external.write_bytes(b"manifest")
        manifest.symlink_to(external)
        with self.assertRaises(LocalReleaseError):
            _native_release_sources(self.selection)

    def test_rejects_malformed_headers(self):
        for header in (
            "no header",
            "---\natom_family: [\n---\n",
            "---\natom_family: TASK\n---\n",
            "---\natom_family: SPEC\nstate: {}\n---\n",
        ):
            with self.subTest(header=header):
                self.source.write_text(header)
                with self.assertRaises(LocalReleaseError):
                    _native_release_sources(self.selection)

    def test_rejects_mismatched_current_filename(self):
        self.carrier(self.source, atom_id="AN-S-2")
        with self.assertRaisesRegex(
            LocalReleaseError, "mismatched Spec filename"
        ):
            _native_release_sources(self.selection)

    def test_rejects_empty_scope(self):
        self.source.unlink()
        with self.assertRaisesRegex(
            LocalReleaseError, "No Active Meta-ontology Specs"
        ):
            _native_release_sources(self.selection)
