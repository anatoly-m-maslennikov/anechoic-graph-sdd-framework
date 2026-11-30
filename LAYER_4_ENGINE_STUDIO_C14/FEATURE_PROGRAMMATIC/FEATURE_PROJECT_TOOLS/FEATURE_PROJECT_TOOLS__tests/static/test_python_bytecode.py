"""Tests for Python launcher bytecode containment checks."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest


from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.language_checks.python_bytecode import (
    check,
    python_findings,
    shell_findings,
    unsafe,
    yaml_findings,
)
from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.test_suite__shared import (
    static_checks,
)


class PythonBytecodeTests(unittest.TestCase):
    def test_python_launch_policy_requires_an_explicit_locked_environment(
        self,
    ):
        root, relative, launcher = self.make_launcher()
        launcher.write_text(
            "#!/usr/bin/env -S uv run --project env --locked python -B\n"
            'command = ["python", "-B", "app.py"]\n',
            encoding="utf-8",
        )
        shell = root / "launch_app"
        shell.write_text(
            "#!/bin/sh\nuv run --project env python -B app.py\n"
            "uv run --project env --locked app.py\n",
            encoding="utf-8",
        )
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()) as out:
            self.assertEqual(1, static_checks.python_launch_policy.check(root))
        errors = out.getvalue()
        self.assertIn(f"{relative}:1: uv shebang", errors)
        self.assertIn(f"{relative}:2: Python launch", errors)
        self.assertIn("launch_app:2: Python launch", errors)
        self.assertIn("launch_app:3: Python launch", errors)

        launcher.write_text("pass\n", encoding="utf-8")
        shell.write_text(
            "#!/bin/sh\nexec uv run --project env --locked python -B app.py\n",
            encoding="utf-8",
        )
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()) as out:
            self.assertEqual(
                0,
                static_checks.python_launch_policy.check(root),
                out.getvalue(),
            )

    def test_bytecode_check_excludes_generated_state(self):
        root, _, launcher = self.make_launcher()
        launcher.touch()
        unsafe_source = (
            "import subprocess\n\n"
            'subprocess.run(["python", "worker.py"], check=True)\n'
        )
        for parent in (root, launcher.parent):
            for name in (".anechoic_runtime", ".anechoic_tmp"):
                folder = parent / name
                (folder / "__pycache__").mkdir(parents=True)
                tracked = folder / "tracked.py"
                tracked.write_text(unsafe_source)
                (folder / "untracked.py").write_text(unsafe_source)
                subprocess.run(
                    ("git", "add", "--force", "--", str(tracked)),
                    cwd=root,
                    check=True,
                )

        with (
            redirect_stdout(StringIO()),
            redirect_stderr(StringIO()) as errors,
        ):
            self.assertEqual(0, check(root), errors.getvalue())

    def test_launch_policy_uses_the_locked_interpreter_in_images(self):
        root, _, launcher = self.make_launcher()
        policy = static_checks.python_launch_policy
        image = root / policy._MCP_DOCKER
        image.mkdir(parents=True)
        dockerfile = image / "Dockerfile"
        dockerfile.write_text(
            "FROM python:3.14\n"
            "RUN python -B -m pip install --no-cache-dir --no-compile uv==0.12.18\n"
            "RUN uv sync --project engine --locked\n"
            'ENTRYPOINT ["/opt/venv/bin/python", "-B", "app.py"]\n'
            "HEALTHCHECK CMD /opt/venv/bin/python -B health.py\n"
        )
        (image / "mcp-http.compose.yaml").write_text(
            "services: {mcp: {healthcheck: {test: [CMD, python, -B, health.py]}}}\n"
        )
        launcher.write_text('command = [sys.executable, "-B", "child.py"]\n')
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()) as out:
            self.assertEqual(0, policy.check(root), out.getvalue())

    def test_launch_policy_rejects_ambient_image_and_host_launches(self):
        root, relative, launcher = self.make_launcher()
        policy = static_checks.python_launch_policy
        launcher.write_text('command = ["/opt/venv/bin/python", "app.py"]\n')
        dockerfile = launcher.with_name("Dockerfile")
        dockerfile.write_text(
            "FROM python:3.14\n"
            "RUN python -B -m pip install uv\n"
            "CMD uv run --project engine --locked python app.py\n"
            'ENTRYPOINT ["/usr/local/bin/python", "app.py"]\n'
        )
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()) as out:
            self.assertEqual(1, policy.check(root))
        errors = out.getvalue()
        self.assertIn(f"{relative}:1: Python launch", errors)
        docker_relative = dockerfile.relative_to(root)
        for line in (2, 3, 4):
            self.assertIn(f"{docker_relative}:{line}: Python launch", errors)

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
        relative = "LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/launcher__shared.py"
        (root / relative).parent.mkdir(parents=True)
        return root, relative, root / relative

    def test_bytecode_check_reports_and_rejects_an_unguarded_launch(self):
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
            self.assertEqual(1, check(root))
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
            self.assertEqual(1, check(root))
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
            self.assertEqual(0, check(root))


if __name__ == "__main__":
    unittest.main()
