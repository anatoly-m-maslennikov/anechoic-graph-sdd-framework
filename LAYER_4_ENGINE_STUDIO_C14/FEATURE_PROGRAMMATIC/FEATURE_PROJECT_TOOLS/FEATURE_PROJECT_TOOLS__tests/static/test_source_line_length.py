"""Verify Git scope and changed-line filtering for EditorConfig Checker."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.test_suite__shared import (
    static_checks,
)
from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.source_inventory import (
    source_line_length as lint,
)


def finding(path, start, additional_lines=0):
    return {
        "location": {
            "path": path,
            "lines": {"begin": start, "end": additional_lines},
        },
        "description": "Line too long",
    }


class SourceLineLengthTests(unittest.TestCase):
    def test_project_switch_controls_the_cli(self):
        with TemporaryDirectory() as directory:
            config = Path(directory) / "pyproject.toml"
            argv = ["source-line-length", "--project-root", directory]
            with (
                patch.object(lint.sys, "argv", argv),
                patch.object(lint, "line_length_findings") as scan,
                redirect_stdout(StringIO()),
            ):
                config.write_text(
                    "[tool.anechoic.test_suite]\n"
                    "enforce_source_line_length = false\n",
                )
                self.assertEqual(lint.main(), 0)
                scan.assert_not_called()

                config = Path(directory) / (
                    "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine/py"
                    "project.toml"
                )
                config.parent.mkdir(parents=True)
                config.write_text(
                    "[tool.anechoic.test_suite]\n"
                    "enforce_source_line_length = true\n",
                )
                scan.return_value = [
                    ("LAYER_5_USER_SETUP_C65/new.py", 1, "Too long")
                ]
                self.assertEqual(lint.main(), 1)
                scan.assert_called_once_with(Path(directory).resolve(), "HEAD")

    def test_reports_new_and_changed_lines_across_file_types(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            paths = self._make_changed_sources(root)
            self._assert_changed_findings(root, *paths)

    def _make_changed_sources(self, root):
        lint.git(root, "init", "--quiet")
        (root / "LAYER_5_USER_SETUP_C65").mkdir()
        script = "LAYER_5_USER_SETUP_C65/start.py"
        old = "LAYER_5_USER_SETUP_C65/old.ts"
        renamed = "LAYER_5_USER_SETUP_C65/renamed file.ts"
        new = "LAYER_5_USER_SETUP_C65/panel.svelte"
        (root / script).write_text("legacy\nold\n")
        (root / old).write_text("unchanged\n")
        lint.git(root, "add", "--all")
        lint.git(
            root,
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.org",
            "commit",
            "--quiet",
            "-m",
            "Baseline",
        )
        lint.git(root, "mv", old, renamed)
        (root / script).write_text("inserted\nlegacy\nedited\n")
        lint.git(root, "add", script)
        (root / new).write_bytes(
            b"untracked\n<!-- " + lint.NEXT_LINE_DIRECTIVE + b" -->\n"
        )
        return script, renamed, new

    def _assert_changed_findings(self, root, script, renamed, new):
        diagnostics = [
            finding(script, 1),
            finding(script, 2, 1),
            finding(renamed, 1),
            finding(new, 1),
        ]
        with patch.object(
            lint,
            "checker_findings",
            return_value=diagnostics,
        ):
            results = lint.line_length_findings(root, "HEAD")
        self.assertEqual(
            [(new, 1), (new, 2), (script, 1), (script, 3)],
            [(path, line) for path, line, _ in results],
        )
        self.assertIn(
            (new, 2, "Next-line suppression is disabled"),
            results,
        )

    def test_static_checks_all_covered_files_and_reports_tool_errors(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            lint.git(root, "init", "--quiet")
            config = root / "pyproject.toml"
            config.write_text(
                "[tool.anechoic.test_suite]\n"
                "enforce_source_line_length = true\n",
            )
            (root / ".editorconfig").write_text("root = true\n")
            path = root / "LAYER_3_DEVOPS_C80/example.tsx"
            path.parent.mkdir()
            path.write_text("x" * 80 + "\n")
            with (
                patch.object(
                    lint,
                    "checker_findings",
                    return_value=[
                        finding("LAYER_3_DEVOPS_C80/example.tsx", 1),
                    ],
                ) as checker,
                redirect_stdout(StringIO()),
            ):
                self.assertEqual(lint.check(root), 1)
                self.assertIn(
                    "LAYER_3_DEVOPS_C80/example.tsx", checker.call_args[0][1]
                )
            with patch.object(
                lint, "checker_findings", side_effect=ValueError("broken")
            ):
                self.assertEqual(lint.check(root), 2)

    def test_real_checker_counts_characters(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".editorconfig").write_text(
                "root = true\n\n[*.py]\nmax_line_length = 79\n",
            )
            (root / "example.py").write_text(
                "\n".join(["x" * 79, "x" * 80, "é" * 79, "é" * 80]) + "\n",
                encoding="utf-8",
            )
            with patch.object(lint, "checker_path", return_value=
                              Path(lint.sys.executable).with_name("ec")):
                results = lint.checker_findings(root, ["example.py"])
            self.assertEqual(
                [2, 4],
                [item["location"]["lines"]["begin"] for item in results],
            )

    def test_prerequisite_requires_locked_tool_only_when_enabled(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "pyproject.toml"
            config.write_text("[tool.anechoic.test_suite]\n"
                              "enforce_source_line_length = false\n")
            with redirect_stderr(StringIO()) as errors:
                self.assertTrue(static_checks._line_length_prerequisite(root))
                config.write_text("[tool.anechoic.test_suite]\n"
                                  "enforce_source_line_length = true\n")
                self.assertEqual(static_checks.check(root), 2)
                self.assertIn("--prepare-environment", errors.getvalue())
                tool = root / "LAYER_4_ENGINE_STUDIO_C14" / (
                    ".venv-dev/Scripts/ec.exe" if lint.sys.platform == "win32"
                    else ".venv-dev/bin/ec"
                )
                tool.parent.mkdir(parents=True)
                tool.touch()
                tool.chmod(0o755)
                self.assertEqual(lint.checker_tool(root), str(tool))
                self.assertTrue(static_checks._line_length_prerequisite(root))

    def test_line_endings_do_not_create_changed_lines(self):
        self.assertEqual(
            {2},
            lint.new_lines(b"old\r\nkeep\r\n", b"keep\nnew\n"),
        )
