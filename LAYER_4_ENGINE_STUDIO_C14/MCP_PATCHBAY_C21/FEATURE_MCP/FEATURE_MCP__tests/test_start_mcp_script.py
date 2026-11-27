"""Contract for the checked-in thin Project MCP bootstrap script."""

import importlib.util
import os
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch


APP = Path(__file__).resolve().parents[1]
SCRIPT = APP / "docker" / "start_mcp.py"


class StartMcpScriptTests(unittest.TestCase):
    def _module(self, script: Path):
        specification = importlib.util.spec_from_file_location(
            "start_mcp_fixture", script
        )
        self.assertIsNotNone(specification)
        module = importlib.util.module_from_spec(specification)
        self.assertIsNotNone(specification.loader)
        specification.loader.exec_module(module)
        return module

    def _deploy(self, root):
        deployed = root / ".anechoic_runtime" / "start_mcp.py"
        deployed.parent.mkdir(parents=True)
        deployed.write_bytes(SCRIPT.read_bytes())
        return deployed

    def _launcher(self, package, text):
        launcher = (
            package / "LAYER_4_ENGINE_STUDIO_C14/MCP_PATCHBAY_C21/FEATURE_MCP/"
            "docker/runtime.py"
        )
        launcher.parent.mkdir(parents=True)
        launcher.write_text(text, encoding="utf-8")
        return launcher

    def test_tracked_bootstrap_delegates_without_settings_parsing(
        self,
    ) -> None:
        source = SCRIPT.read_text(encoding="utf-8")

        self.assertIn("runtime.py", source)
        self.assertIn("project-mcp", source)
        self.assertNotIn("project_mcp_configuration", source)
        self.assertNotIn("anechoic_project_settings.toml", source)

    def test_direct_execution_preserves_uv_and_script_arguments(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = root / "script with spaces.py"
            shutil.copy2(SCRIPT, script)
            uv = root / "uv"
            uv.write_text(
                "#!/bin/sh\nprintf '%s\\n' \"$@\"\n", encoding="utf-8"
            )
            uv.chmod(0o755)
            result = subprocess.run(
                [str(script), "--project-root", "path with spaces"],
                env={**os.environ, "PATH": str(root)},
                text=True,
                capture_output=True,
                check=True,
            )
        self.assertEqual(
            [
                "run",
                "--no-project",
                "--isolated",
                "--managed-python",
                "--python",
                "3.14",
                "--no-env-file",
                "python",
                "-B",
                "-I",
                str(script),
                "--project-root",
                "path with spaces",
            ],
            result.stdout.splitlines(),
        )

    def test_main_uses_locked_uv_project_mcp_url_handoff_only(self) -> None:
        module = self._module(SCRIPT)
        root = APP.parents[2]
        image = "sha256:" + "a" * 64

        with patch.object(
            module.subprocess,
            "run",
            return_value=SimpleNamespace(returncode=0),
        ) as run:
            self.assertEqual(
                0,
                module.main(
                    [
                        "--project-root",
                        str(root),
                        "--source-root",
                        str(root),
                        "--port",
                        "56317",
                        "--image",
                        image,
                        "--no-build",
                    ]
                ),
            )

        command = run.call_args.args[0]
        self.assertEqual(1800, run.call_args.kwargs["timeout"])
        self.assertEqual("uv", command[0])
        self.assertIn("--locked", command)
        self.assertIn("project-mcp", command)
        self.assertEqual(
            ["--output", "url"],
            command[command.index("--output") : command.index("--output") + 2],
        )
        self.assertEqual(
            ["--port", "56317"],
            command[command.index("--port") : command.index("--port") + 2],
        )
        self.assertEqual(image, command[command.index("--image") + 1])
        self.assertIn("--no-build", command)
        self.assertNotIn("docker", command)
        self.assertNotIn("worker", command)
        self.assertNotIn("workflow", command)

    def test_launcher_timeout_is_reported(self) -> None:
        module = self._module(SCRIPT)
        root = APP.parents[2]
        with patch.object(
            module.subprocess,
            "run",
            side_effect=subprocess.TimeoutExpired("uv", 1800),
        ):
            self.assertEqual(
                2,
                module.main(
                    ["--project-root", str(root), "--source-root", str(root)]
                ),
            )

    def test_deployed_bootstrap_uses_selected_package(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory(
            prefix="anechoic-start-mcp-", ignore_cleanup_errors=True
        ) as temporary:
            root = Path(temporary).resolve()
            deployed = self._deploy(root)
            digest = "a" * 64
            package = root / ".anechoic_install" / "releases" / digest
            launcher = self._launcher(
                package, "# installed launcher fixture\n"
            )
            (root / ".anechoic_install" / "current.toml").write_text(
                f'schema_version = 1\nrelease_relpath = "releases/{digest}"\n',
                encoding="utf-8",
            )
            module = self._module(deployed)

            with patch.object(
                module.subprocess,
                "run",
                return_value=SimpleNamespace(returncode=0),
            ) as run:
                self.assertEqual(0, module.main(["--project-root", str(root)]))

        command = run.call_args.args[0]
        self.assertEqual(
            str(
                package.resolve()
                / "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine"
            ),
            command[command.index("--project") + 1],
        )
        self.assertIn(str(launcher), command)
        self.assertEqual(
            ["--source-root", str(package.resolve())],
            command[
                command.index("--source-root") : command.index("--source-root")
                + 2
            ],
        )
        self.assertNotIn("worker", command)
        self.assertNotIn("workflow", command)

    def test_deployed_bootstrap_uses_local_package_and_paths(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory(
            prefix="anechoic-start-mcp-", ignore_cleanup_errors=True
        ) as temporary:
            root = Path(temporary).resolve()
            deployed = self._deploy(root)
            package = (
                root / ".anechoic_runtime" / "simple_local_release" / "package"
            )
            launcher = self._launcher(
                package, "# simple local package launcher\n"
            )
            module = self._module(deployed)

            with patch.object(
                module.subprocess,
                "run",
                return_value=SimpleNamespace(returncode=0),
            ) as run:
                self.assertEqual(0, module.main(["--project-root", str(root)]))

        command = run.call_args.args[0]
        environment = run.call_args.kwargs["env"]
        self.assertEqual(
            str(
                package.resolve()
                / "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine"
            ),
            command[command.index("--project") + 1],
        )
        self.assertIn(str(launcher.resolve()), command)
        self.assertEqual(
            str(root / ".anechoic_runtime" / "launcher-venv"),
            environment["UV_PROJECT_ENVIRONMENT"],
        )
        self.assertEqual(
            str(root / ".anechoic_tmp" / "cache" / "uv"),
            environment["UV_CACHE_DIR"],
        )

    def test_malformed_installed_selector_fails_closed_without_fallback(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory(
            prefix="anechoic-start-mcp-", ignore_cleanup_errors=True
        ) as temporary:
            repository = Path(temporary).resolve() / "repository"
            root = repository / "project"
            deployed = self._deploy(root)
            enclosing_launcher = (
                repository
                / "LAYER_4_ENGINE_STUDIO_C14/MCP_PATCHBAY_C21/FEATURE_MCP/"
                "docker/runtime.py"
            )
            enclosing_launcher.parent.mkdir(parents=True)
            enclosing_launcher.write_text(
                "# enclosing checkout launcher\n", encoding="utf-8"
            )
            (root / ".anechoic_install").mkdir()
            (root / ".anechoic_install" / "current.toml").write_text(
                'release_relpath = "releases/not-a-digest"\n', encoding="utf-8"
            )
            module = self._module(deployed)
            with patch.object(module.subprocess, "run") as run:
                with self.assertRaises(SystemExit) as error:
                    module.main(["--project-root", str(root)])

        self.assertEqual(2, error.exception.code)
        run.assert_not_called()

    def test_nested_project_prefers_selected_package(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory(
            prefix="anechoic-start-mcp-", ignore_cleanup_errors=True
        ) as temporary:
            repository = Path(temporary).resolve() / "repository"
            root = repository / "project"
            deployed = self._deploy(root)
            enclosing_launcher = (
                repository
                / "LAYER_4_ENGINE_STUDIO_C14/MCP_PATCHBAY_C21/FEATURE_MCP/"
                "docker/runtime.py"
            )
            enclosing_launcher.parent.mkdir(parents=True)
            enclosing_launcher.write_text(
                "# enclosing checkout launcher\n", encoding="utf-8"
            )
            digest = "b" * 64
            package = root / ".anechoic_install" / "releases" / digest
            launcher = self._launcher(package, "# selected package launcher\n")
            (root / ".anechoic_install" / "current.toml").write_text(
                f'schema_version = 1\nrelease_relpath = "releases/{digest}"\n',
                encoding="utf-8",
            )
            module = self._module(deployed)
            with patch.object(
                module.subprocess,
                "run",
                return_value=SimpleNamespace(returncode=0),
            ) as run:
                self.assertEqual(0, module.main([]))

        command = run.call_args.args[0]
        self.assertEqual(
            str(root.resolve()), command[command.index("--project-root") + 1]
        )
        self.assertEqual(
            str(
                package.resolve()
                / "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine"
            ),
            command[command.index("--project") + 1],
        )
        self.assertIn(str(launcher.resolve()), command)


if __name__ == "__main__":
    unittest.main()
