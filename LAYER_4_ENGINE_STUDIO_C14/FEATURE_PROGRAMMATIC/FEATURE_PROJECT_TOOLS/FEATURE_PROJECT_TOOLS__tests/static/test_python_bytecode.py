"""Tests for Python launcher bytecode containment checks."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS import python_bytecode

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.test_suite__shared import (
    CODE_ROOTS,
    run_full_suite,
)
from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.test_suite__shared import (
    python_findings,
    shell_findings,
    unsafe,
    yaml_findings,
)


class PythonBytecodeTests(unittest.TestCase):
    def test_generated_state_directories_are_pruned(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            generated = {
                parent / name
                for parent in (root, root / "src")
                for name in (".anechoic_runtime", ".anechoic_tmp")
            }
            authored = root / "src" / ".anechoic_runtime_source"
            for folder in generated | {authored}:
                (folder / "__pycache__").mkdir(parents=True)

            with patch.object(os, "scandir", wraps=os.scandir) as scan:
                findings = list(python_bytecode.cache_findings(root))

            self.assertEqual(
                [
                    "src/.anechoic_runtime_source/__pycache__: bytecode "
                    "cache outside .anechoic_tmp"
                ],
                findings,
            )
            visited = {Path(call.args[0]) for call in scan.call_args_list}
            self.assertTrue(generated.isdisjoint(visited))

    def test_generated_launchers_are_excluded_from_git_inventory(self):
        root, relative, launcher = self.make_launcher()
        launcher.touch()
        for name in (".anechoic_runtime", ".anechoic_tmp"):
            folder = launcher.parent / name
            folder.mkdir()
            tracked = folder / "tracked.py"
            tracked.touch()
            (folder / "untracked.py").touch()
            subprocess.run(
                ("git", "add", "--force", "--", str(tracked)),
                cwd=root,
                check=True,
            )

        self.assertEqual([Path(relative)], python_bytecode.paths(root))

    def test_interpreter_options_stop_at_target(self):
        self.assertTrue(unsafe(["python", "app.py", "-B"]))
        self.assertTrue(unsafe(["python", "-m", "tool", "-B"]))
        self.assertFalse(unsafe(["python", "-B", "app.py"]))
        self.assertFalse(
            unsafe(
                [
                    "python",
                    "-X",
                    "pycache_prefix=.anechoic_tmp/cache",
                    "-m",
                    "tool",
                ]
            )
        )
        self.assertTrue(
            unsafe(["python", "-X", "pycache_prefix=/tmp/cache", "app.py"])
        )
        self.assertTrue(unsafe(["python", "-Wignore::Broken", "app.py"]))
        self.assertTrue(
            unsafe(["PYTHONDONTWRITEBYTECODE=1", "python", "-I", "app.py"])
        )
        self.assertTrue(unsafe(["python", "-B", "-m", "compileall", "."]))
        self.assertTrue(unsafe(["uv", "sync", "--compile-bytecode"]))
        self.assertFalse(unsafe(["uv", "python", "find", "3.14"]))

    def test_python_argv(self):
        source = (
            'command = [sys.executable, "app.py"]\n'
            'subprocess.run(["uv", "run", "python", "-B", "-m", "tool"])\n'
            'subprocess.run([sys.executable, "-X", '
            + 'f"pycache_prefix={root}/.anechoic_tmp/cache", "app.py"])\n'
            'py_compile.compile("app.py", cfile="scope.bin")\n'
        )
        self.assertEqual(python_findings(source), [1])

    def test_shell_and_docs(self):
        source = (
            "python app.py\nPYTHONDONTWRITEBYTECODE=1 python app.py\npython "
            "-B app.py\n"
        )
        self.assertEqual(shell_findings(source), [1])
        docs = "Use python app.py here.\n```sh\npython app.py\n```\n"
        self.assertEqual(shell_findings(docs, markdown=True), [3])
        joined = (
            "uv run \\\n  python app.py\npython -B app.py && python app.py\n"
        )
        self.assertEqual(shell_findings(joined), [1, 3])

    def test_container_and_workflow_commands(self):
        docker = (
            'FROM python:3.14\nENTRYPOINT ["python", "app.py"]\nRUN python -B '
            "app.py\n"
        )
        self.assertEqual(shell_findings(docker, docker=True), [2])
        yaml = (
            "jobs:\n  - run: |\n      python app.py\n  - test: [CMD, python, "
            "app.py]\n"
        )
        self.assertEqual(sorted(yaml_findings(yaml)), [3, 4])

    def make_launcher(self):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        subprocess.run(("git", "init", "--quiet", str(root)), check=True)
        for name in CODE_ROOTS:
            (root / name).mkdir(parents=True, exist_ok=True)
        config = (
            root
            / "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72"
            / "engine/pyproject.toml"
        )
        config.parent.mkdir(parents=True)
        config.write_text("[tool.ruff]\n", encoding="utf-8")
        (root / "LAYER_3_DEVOPS_C80/_bypass__shared.py").touch()
        relative = "LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/launcher__shared.py"
        return root, relative, root / relative

    def test_static_phase_reports_and_rejects_an_unguarded_launch(self):
        root, relative, launcher = self.make_launcher()
        unsafe_source = (
            "import subprocess\n\n"
            'subprocess.run(["python", "worker.py"], check=True)\n'
        )
        launcher.write_text(unsafe_source, encoding="utf-8")
        with (
            redirect_stdout(StringIO()),
            redirect_stderr(StringIO()) as errors,
        ):
            self.assertEqual(1, run_full_suite(root, phase="static"))
        self.assertIn(
            (
                f"{relative}"
                ":3: Python launch may write bytecode outside .anechoic_tmp"
            ),
            errors.getvalue(),
        )
        launcher.write_text(
            unsafe_source.replace('"python",', '"python", "-B",'),
            encoding="utf-8",
        )
        outside = launcher.parent / "__pycache__"
        outside.mkdir()
        with (
            redirect_stdout(StringIO()),
            redirect_stderr(StringIO()) as errors,
        ):
            self.assertEqual(1, run_full_suite(root, phase="static"))
        self.assertIn(
            (
                "LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/__pycache__: bytecode "
                "cache outside .anechoic_tmp"
            ),
            errors.getvalue(),
        )
        temporary = root / ".anechoic_tmp"
        temporary.mkdir()
        outside.rename(temporary / "__pycache__")
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            self.assertEqual(0, run_full_suite(root, phase="static"))


if __name__ == "__main__":
    unittest.main()
