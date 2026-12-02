"""Verify release image admission and immutable Docker identities."""

from unittest.mock import patch

from LAYER_1_BUILD_IMAGE_C81 import release_images as images
from LAYER_1_BUILD_IMAGE_C81.image_identity.image_identity__shared import (
    LICENSE_INPUTS,
)


from ._release_image_fixture import ReleaseImageFixture


class ReleaseImagesTests(ReleaseImageFixture):
    def test_delivery_sources_are_fingerprinted_and_copied(self):
        manager = self.make_manager()
        before = manager.identity()
        path = self.package / "LAYER_2_META_METHODOLOGY_C58/AN-S-1-source.md"
        path.write_text("updated source")
        self.assertNotEqual(before.fingerprint, manager.identity().fingerprint)
        manager.resolve()
        for layer in (
            "LAYER_1_META_ONTOLOGY_C9",
            "LAYER_2_META_METHODOLOGY_C58",
        ):
            self.assertIn(layer + "/AN-S-1-source.md", self.captured)

    def test_delivery_sources_are_required(self):
        manager = self.make_manager()
        (self.package / "LAYER_1_META_ONTOLOGY_C9/AN-S-1-source.md").unlink()
        with self.assertRaisesRegex(
            ValueError, "delivery sources unavailable"
        ):
            manager.identity()

    def test_exporter_changes_release_fingerprint(self):
        manager = self.make_manager()
        before = manager.identity(use_packaged_assets=True)
        exporter = (
            self.package
            / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/API_BACKEND_C116/openapi.py"
        )
        exporter.write_text("changed exporter")
        after = manager.identity(use_packaged_assets=True)
        self.assertNotEqual(before.fingerprint, after.fingerprint)
        self.assertIn(
            exporter.relative_to(self.package).as_posix(),
            {row[0] for row in after.manifest},
        )

    def test_license_edits_keep_the_runtime_fingerprint(self):
        manager = self.make_manager()
        baseline = manager.identity()
        for relative in LICENSE_INPUTS:
            with self.subTest(relative=relative):
                (self.package / relative).write_text("Updated notice\n")
                updated = manager.identity()
                self.assertEqual(baseline.fingerprint, updated.fingerprint)
                self.assertNotEqual(baseline.manifest, updated.manifest)
                baseline = updated

    def test_registry_identity_uses_backend_asset(self):
        expected = (
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/"
            "FEATURE_IWE_CONSOLE_BACKEND/tool_registry.json"
        )
        self.assertEqual(expected, images.TOOL_REGISTRY)
        manager = self.make_manager()
        before = manager.identity(use_packaged_assets=True)
        self.assertEqual(
            [expected],
            [
                path
                for path, _, _ in before.manifest
                if path.endswith("tool_registry.json")
            ],
        )
        (self.package / expected).write_text("changed")
        self.assertNotEqual(
            before.fingerprint,
            manager.identity(use_packaged_assets=True).fingerprint,
        )

    def test_current_stack_excludes_beta_components_and_fingerprints_selector(
        self,
    ):
        manager = self.make_manager()
        baseline = manager.identity()
        beta = (
            self.package
            / images.ENGINE
            / "COMPONENT_beta_C123"
            / "nested"
            / "source.py"
        )
        beta.parent.mkdir(parents=True)
        beta.write_text("beta")
        self.assertEqual(baseline, manager.identity())
        selector = (
            self.package
            / "LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/project.toml"
        )
        selector.write_text('stack = "current"\n')
        selected = manager.identity()
        self.assertNotEqual(baseline.fingerprint, selected.fingerprint)
        self.assertIn(
            "LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/project.toml",
            [path for path, _, _ in selected.manifest],
        )
        beta.write_text("changed")
        self.assertEqual(selected, manager.identity())
        manager.resolve()
        self.assertFalse(
            any("COMPONENT_beta_C123" in path for path in self.captured)
        )
        self.assertIn(
            "LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/project.toml",
            self.captured,
        )
        self.assertNotIn("--target", self.build_args)

    def test_current_image_copies_and_hashes_only_c115_build_inputs(self):
        manager = self.make_manager()
        relative = images.ENGINE + "/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115"
        kernel = self.package / relative
        source = (
            "src/typed_publication/audit.sql",
            "src/typed_publication.rs",
        )
        excluded = (
            "README.md",
            "src/notes.txt",
            "target/generated.rs",
            "tests/smoke.rs",
        )
        for name in (*source, *excluded):
            path = kernel / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("initial")
        required = (
            "Cargo.toml",
            "Cargo.lock",
            "rust-toolchain.toml",
            "src/main.rs",
        )
        baseline = manager.identity()
        for name in (*required, *source):
            with self.subTest(input=name):
                file = kernel / name
                original = file.read_text()
                file.write_text("changed")
                self.assertNotEqual(
                    baseline.fingerprint, manager.identity().fingerprint
                )
                file.write_text(original)
        for name in excluded:
            (kernel / name).write_text("changed")
        self.assertEqual(baseline, manager.identity())
        manager.resolve()
        self.assertEqual(
            {f"{relative}/{name}" for name in (*required, *source)},
            {
                name
                for name in self.captured
                if name.startswith(relative + "/")
            },
        )

    def test_current_image_refuses_missing_or_linked_c115_inputs(self):
        manager = self.make_manager()
        kernel = (
            self.package
            / images.ENGINE
            / "FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115"
        )
        lock = kernel / "Cargo.lock"
        lock.unlink()
        with self.assertRaisesRegex(
            ValueError, "image input unavailable: .*Cargo.lock"
        ):
            manager.resolve()
        lock.symlink_to(kernel / "Cargo.toml")
        with self.assertRaisesRegex(
            ValueError, "image input unavailable: .*Cargo.lock"
        ):
            manager.resolve()
        self.assertEqual([], self.commands)

    def test_invalid_and_retired_selectors_fail_before_docker(self):
        manager = self.make_manager()
        selector = (
            self.package
            / "LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/project.toml"
        )
        for contents, message in (
            (b'stack = "beta"\n', "invalid project.toml"),
            (b'stack = "beta_next"\n', "invalid project.toml"),
            (b'stack = "other"\n', "invalid project.toml"),
            (b'stack = "current"\nextra = 1\n', "invalid project.toml"),
            (b'stack = ["current"]\n', "invalid project.toml"),
            (b"\xff", "invalid project.toml"),
            (b" " * 65537, "invalid project.toml"),
        ):
            with self.subTest(contents=contents[:40]):
                selector.write_bytes(contents)
                with self.assertRaisesRegex(ValueError, message):
                    manager.resolve()
        selector.unlink()
        selector.symlink_to(self.package / "version.toml")
        with self.assertRaisesRegex(ValueError, "invalid project.toml"):
            manager.resolve()
        selector.unlink()
        selector.parent.rmdir()
        selector.parent.symlink_to(self.package, target_is_directory=True)
        (self.package / "project.toml").write_text('stack = "current"\n')
        with self.assertRaisesRegex(ValueError, "invalid project.toml"):
            manager.resolve()
        self.assertEqual({}, self.labels)
        self.assertEqual([], self.commands)

    def test_admission_requires_current_if_stack_label_is_present(self):
        manager = self.make_manager()
        manager.resolve()
        stack = "org.anechoic.runtime.stack"
        self.labels[stack] = "current"
        self.assertEqual(self.image, manager.resolve(explicit_id=self.image))
        for invalid in ("beta", "beta_next", None):
            with self.subTest(stack=invalid):
                self.labels[stack] = invalid
                with self.assertRaisesRegex(RuntimeError, "image admission"):
                    manager.resolve(explicit_id=self.image)

    def test_selector_change_during_inventory_fails(self):
        manager = self.make_manager()
        selector = (
            self.package
            / "LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/project.toml"
        )
        selector.write_text('stack = "current"\n')
        original_files = manager._files

        def change_selector():
            result = original_files()
            selector.write_text('stack = "current" # changed\n')
            return result

        with patch.object(manager, "_files", side_effect=change_selector):
            with self.assertRaisesRegex(
                ValueError, "image stack selection changed"
            ):
                manager.resolve()
        self.assertEqual([], self.build_args)
