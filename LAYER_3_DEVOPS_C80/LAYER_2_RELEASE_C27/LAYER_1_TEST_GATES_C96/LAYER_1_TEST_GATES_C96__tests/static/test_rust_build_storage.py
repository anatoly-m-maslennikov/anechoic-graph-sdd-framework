"""Checks for the repository Rust build storage policy."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from LAYER_1_TEST_GATES_C96.source_inventory import rust_build_storage as check


class RustBuildStorageTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        (self.root / ".cargo").mkdir()
        self.config = self.root / ".cargo/config.toml"
        self.config.write_text(
            '[build]\ntarget-dir = ".anechoic_build/rust/target"\n'
        )

    def findings(self, paths=()):
        with patch.object(
            check.sources, "repository_paths", return_value=set(paths)
        ):
            return check.findings(self.root)

    def test_valid_configuration(self):
        self.assertEqual(self.findings(), [])

    def test_missing_or_wrong_target(self):
        self.config.unlink()
        self.assertTrue(self.findings())
        self.config.write_text('[build]\ntarget-dir = "target"\n')
        self.assertTrue(self.findings())

    def test_nested_override_is_reported(self):
        rel = Path("crate/.cargo/config.toml")
        (self.root / rel).parent.mkdir(parents=True)
        (self.root / rel).write_text('[build]\ntarget-dir = "target"\n')
        self.assertIn("nested Rust storage override", self.findings([rel])[0])

    def test_unrelated_nested_setting_is_allowed(self):
        rel = Path("crate/.cargo/config.toml")
        (self.root / rel).parent.mkdir(parents=True)
        (self.root / rel).write_text("[net]\noffline = true\n")
        self.assertEqual(self.findings([rel]), [])

    def test_root_env_override_is_reported(self):
        with self.config.open("a") as stream:
            stream.write('[env]\nCARGO_TARGET_DIR = "target"\n')
        self.assertTrue(self.findings())

    def test_legacy_root_config_is_reported(self):
        (self.root / ".cargo/config").write_text("")
        self.assertTrue(self.findings())

    def test_nested_environment_override_is_reported(self):
        rel = Path("crate/.cargo/config.toml")
        (self.root / rel).parent.mkdir(parents=True)
        (self.root / rel).write_text('[env]\nCARGO_TARGET_DIR = "target"\n')
        self.assertIn("nested Rust storage override", self.findings([rel])[0])
