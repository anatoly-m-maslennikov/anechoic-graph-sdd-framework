import hashlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[8]
TOOLS = ROOT / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS"
MCP = (
    ROOT
    / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP"
)

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.FEATURE_IWE_CONSOLE_BACKEND__shared import (  # noqa: E402
    HostRuntimeConfig,
    HostRuntimeConfigError,
    load_host_runtime_config,
    resolve_host_project,
)
from ...launch.group_1 import test_native_startup  # noqa: E402


class HostRuntimeConfigTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name).resolve()
        self.projects = self.base / "My_Repos"
        self.projects.mkdir()
        self.config = (
            self.base
            / "config"
            / "FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.runtime.toml"
        )
        self._make_project("alpha")
        self._make_project("beta")

    def tearDown(self):
        self.temp.cleanup()

    def _make_project(self, name: str, prefix: str = "DUP") -> Path:
        root = self.projects / name
        control = root / f".anechoic_{name}"
        test_native_startup.RuntimeSelectionTests.manifest(
            self, control, name=name, prefix=prefix, component="C00"
        )
        return root

    def _write_config(
        self, body: str | None = None, path: Path | None = None
    ) -> Path:
        path = path or self.config
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            body
            or (
                'schema_version = 1\n[shared_mcp]\nprojects_root = "'
                f"{self.projects}"
                '"\nhttp_port = 54321\n'
            ),
            encoding="utf-8",
        )
        return path

    def test_loads_valid_config_and_provenance(self):
        path = self._write_config()
        config = load_host_runtime_config(path)
        self.assertIsInstance(config, HostRuntimeConfig)
        self.assertEqual(path, config.source_path)
        self.assertEqual(self.projects, config.projects_root)
        self.assertEqual(2, config.max_loaded_projects)
        self.assertEqual("INFO", config.log_level)
        self.assertEqual(
            hashlib.sha256(path.read_bytes()).hexdigest(), config.raw_sha256
        )
        self.assertEqual(64, len(config.shared_runtime_id))
        self.assertTrue(config.shared_runtime_id == config.shared_runtime_id)

    def test_mounted_folder_uses_image_defaults_and_refuses_invalid_override(
        self,
    ):
        carrier = self.projects / ".anechoic_global_runtime_settings.toml"
        with patch.dict(os.environ, {"ANECHOIC_DEFAULT_HTTP_PORT": "17443"}):
            default = load_host_runtime_config(mounted_folder=self.projects)
            self.assertEqual(self.projects, default.projects_root)
            self.assertEqual(17443, default.http_port)
            self.assertIsNone(default.raw_sha256)
            self.assertFalse(default.single_project)
            carrier.write_text("[retention]\ntemporary_hours = 7\n")
            retention_only = load_host_runtime_config(
                mounted_folder=self.projects
            )
            self.assertEqual(17443, retention_only.http_port)
            self.assertFalse(retention_only.single_project)
            carrier.write_text("[container]\nhttp_port = 18443\n")
            override = load_host_runtime_config(mounted_folder=self.projects)
            self.assertEqual(18443, override.http_port)
            self.assertEqual(
                default.shared_runtime_id, override.shared_runtime_id
            )
            carrier.write_text("[container]\nhttp_port = false\n")
            with self.assertRaises(HostRuntimeConfigError):
                load_host_runtime_config(mounted_folder=self.projects)
            carrier.write_text('[container]\nmode = "project"\n')
            with self.assertRaisesRegex(
                HostRuntimeConfigError, "requires container.mode = projects"
            ):
                load_host_runtime_config(mounted_folder=self.projects)

    def test_loads_mounted_setup_settings(self):
        path = self.projects / ".anechoic_runtime_config.toml"
        for mode in ("project", "projects"):
            with self.subTest(mode=mode):
                self._write_config(
                    "schema_version = 1\n[container]\nhttp_port = 54321\n"
                    f'mode = "{mode}"\nmax_loaded_projects = 3\n'
                    'workbench_storage = "memory"\njournal_storage = "duckdb"\n'
                    'log_level = "DEBUG"\n',
                    path,
                )
                config = load_host_runtime_config(path)
                self.assertEqual(self.projects, config.projects_root)
                self.assertEqual(mode == "project", config.single_project)
                self.assertEqual(54321, config.http_port)
                self.assertEqual(3, config.max_loaded_projects)
                self.assertEqual("memory", config.workbench_storage)
                self.assertEqual("duckdb", config.journal_storage)
                self.assertEqual("DEBUG", config.log_level)
                self.assertEqual(
                    hashlib.sha256(path.read_bytes()).hexdigest(),
                    config.raw_sha256,
                )

    def test_logging_levels_are_exact_and_the_table_has_no_other_keys(self):
        original = self._write_config().read_text()
        for level in ("DEBUG", "INFO", "WARNING", "ERROR"):
            with self.subTest(level=level):
                path = self._write_config(
                    original + f'[logging]\nlevel="{level}"\n'
                )
                self.assertEqual(
                    level, load_host_runtime_config(path).log_level
                )
        for suffix in (
            'level="ERROR "\n',
            'level=""\n',
            "level=20\n",
            'other="DEBUG"\n',
        ):
            with (
                self.subTest(suffix=suffix),
                self.assertRaisesRegex(HostRuntimeConfigError, "logging"),
            ):
                load_host_runtime_config(
                    self._write_config(original + "[logging]\n" + suffix)
                )

    def test_optional_capacity_and_default_xdg_path_do_not_write(self):
        path = self._write_config(
            f'schema_version = 1\n[shared_mcp]\nprojects_root = "{self.projects}"\n'
            "http_port = 1\nmax_loaded_projects = 64\n"
        )
        self.assertEqual(
            64, load_host_runtime_config(path).max_loaded_projects
        )
        xdg = self.base / "xdg"
        default = xdg / "anechoic/runtime.toml"
        self._write_config(path=default)
        with patch.dict(os.environ, {"XDG_CONFIG_HOME": str(xdg)}):
            config = load_host_runtime_config()
        self.assertEqual(default, config.source_path)
        self.assertFalse((xdg / "anechoic/runtime.toml.tmp").exists())
        with self.assertRaises(HostRuntimeConfigError):
            load_host_runtime_config(self.base / "missing.toml")

    def test_rejects_unknown_keys_and_non_exact_numbers(self):
        cases = (
            "schema_version = 1\nextra = true\n",
            (
                'schema_version = 1\n[shared_mcp]\nprojects_root = "%s"\n'
                "http_port = 1\nextra = 1\n"
            )
            % self.projects,
            "schema_version = true\n",
            (
                'schema_version = 1\n[shared_mcp]\nprojects_root = "'
                f"{self.projects}"
                '"\nhttp_port = true\n'
            ),
            (
                'schema_version = 1\n[shared_mcp]\nprojects_root = "'
                f"{self.projects}"
                '"\nhttp_port = 65536\n'
            ),
            (
                'schema_version = 1\n[shared_mcp]\nprojects_root = "'
                f"{self.projects}"
                '"\nmax_loaded_projects = 65\n'
            ),
        )
        for body in cases:
            with (
                self.subTest(body=body),
                self.assertRaises(HostRuntimeConfigError),
            ):
                load_host_runtime_config(self._write_config(body))

    def test_rejects_unsafe_roots_and_config_files(self):
        for root in (self.base / "missing", Path("/")):
            body = (
                'schema_version = 1\n[shared_mcp]\nprojects_root = "'
                f"{root}"
                '"\nhttp_port = 1\n'
            )
            with (
                self.subTest(root=root),
                self.assertRaises(HostRuntimeConfigError),
            ):
                load_host_runtime_config(self._write_config(body))
        target = self.base / "real.toml"
        self._write_config(path=target)
        link = self.base / "link.toml"
        link.symlink_to(target)
        with self.assertRaises(HostRuntimeConfigError):
            load_host_runtime_config(link)
        oversized = self.base / "oversized.toml"
        self._write_config("x" * 4097, oversized)
        with self.assertRaises(HostRuntimeConfigError):
            load_host_runtime_config(oversized)

    def test_resolves_two_projects_without_prefix_identity_collision(self):
        config = load_host_runtime_config(self._write_config())
        alpha = resolve_host_project(config, self.projects / "alpha")
        beta = config.resolve_project(self.projects / "beta")
        self.assertNotEqual(alpha.instance_id, beta.instance_id)
        self.assertEqual("DUP", alpha.project_prefix)
        self.assertEqual("DUP", beta.project_prefix)

    def test_resolve_rejects_outside_parent_traversal_and_symlink_aliases(
        self,
    ):
        config = load_host_runtime_config(self._write_config())
        outside = self.base / "outside"
        outside.mkdir()
        link = self.projects / "alias"
        link.symlink_to(self.projects / "alpha", target_is_directory=True)
        for candidate in (
            self.projects,
            outside,
            self.projects / "missing",
            self.projects / "..",
            link,
        ):
            with (
                self.subTest(candidate=candidate),
                self.assertRaises(ValueError),
            ):
                resolve_host_project(config, candidate)

    def _assert_manifest_defaults(self, selection, config, root):
        from dataclasses import replace

        with patch(
            (
                "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND."
                "project_admission.select_runtime_project"
            ),
            return_value=replace(
                selection,
                parameters={"runtime": {"workbench": {"storage": "disk"}}},
            ),
        ):
            resolved = resolve_host_project(config, root)
        self.assertEqual(
            "disk", resolved.parameters["runtime"]["workbench"]["storage"]
        )
        self.assertEqual(
            "duckdb", resolved.parameters["runtime"]["journal"]["storage"]
        )
        with patch(
            (
                "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND."
                "project_admission.select_runtime_project"
            ),
            return_value=replace(
                selection,
                parameters={
                    "runtime": {
                        "workbench": {"storage": "memory"},
                        "iwe_console": {"storage": "disk"},
                    }
                },
            ),
        ):
            resolved = resolve_host_project(config, root)
        self.assertEqual(
            "disk", resolved.parameters["runtime"]["iwe_console"]["storage"]
        )
        self.assertEqual(
            "memory", resolved.parameters["runtime"]["workbench"]["storage"]
        )

    def test_single_project_and_defaults_are_applied_without_overriding_manifest(
        self,
    ):
        root = self.projects / "alpha"
        path = self._write_config(
            f'schema_version = 1\n[shared_mcp]\nproject_root = "{root}"\nhttp_port = 1\n'
            '[project_defaults]\nworkbench_storage = "memory"\njournal_storage = "duckdb"\n'
        )
        config = load_host_runtime_config(path)
        self.assertTrue(config.single_project)
        selection = resolve_host_project(config, root)
        self.assertEqual(
            "memory", selection.parameters["runtime"]["iwe_console"]["storage"]
        )
        self.assertEqual(
            "duckdb", selection.parameters["runtime"]["journal"]["storage"]
        )
        with self.assertRaises(ValueError):
            resolve_host_project(config, self.projects / "beta")
        with self.assertRaises(ValueError):
            resolve_host_project(config, root / ".anechoic_alpha")
        self._assert_manifest_defaults(selection, config, root)

    def test_rejects_ambiguous_roots_and_invalid_defaults(self):
        prefix = (
            'schema_version = 1\n[shared_mcp]\nproject_root = "'
            f"{self.projects}"
            '"\nhttp_port = 1\n'
        )
        for suffix in (
            f'projects_root = "{self.projects}"\n',
            '[project_defaults]\nworkbench_storage = "other"\n',
            '[project_defaults]\njournal_storage = "other"\n',
            '[project_defaults]\nunknown = "disk"\n',
        ):
            with (
                self.subTest(suffix=suffix),
                self.assertRaises(HostRuntimeConfigError),
            ):
                load_host_runtime_config(self._write_config(prefix + suffix))

    def test_resolve_requires_the_declared_prefix(self):
        config = load_host_runtime_config(self._write_config())
        root = self._make_project("missing-prefix", prefix="")
        with self.assertRaises(ValueError):
            resolve_host_project(config, root)


if __name__ == "__main__":
    unittest.main()
