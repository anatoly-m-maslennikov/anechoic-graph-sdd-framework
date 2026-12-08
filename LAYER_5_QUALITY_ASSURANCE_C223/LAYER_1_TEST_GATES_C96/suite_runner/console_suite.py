"""Run and discover the Console tests through the package commands."""

import glob
import json
import os
from pathlib import Path
import shlex
import subprocess
from tempfile import TemporaryDirectory

from .suite_preflight import FRONTEND, WORKBENCH_CACHE

_NODE_SUITES = ("test:workspace", "test:mcp-app")


def run_console(root):
    env = os.environ.copy()
    env.setdefault(
        "PLAYWRIGHT_BROWSERS_PATH",
        str(root / WORKBENCH_CACHE / "playwright-browsers"),
    )
    for name in _NODE_SUITES:
        status = subprocess.run(
            ("npm", "run", name), cwd=root / FRONTEND, env=env, check=False
        ).returncode
        if status:
            return status
    return 0


def _node_test_files(frontend):
    scripts = json.loads((frontend / "package.json").read_text())["scripts"]
    for name in _NODE_SUITES:
        tokens = shlex.split(scripts[name])
        patterns = tokens[tokens.index("--test") + 1 :]
        if not patterns:
            raise ValueError(f"{name} has no Node test files")
        for pattern in patterns:
            matches = glob.glob(str(frontend / pattern), recursive=True)
            if not matches:
                raise ValueError(f"{name} matches no tests: {pattern}")
            yield from (Path(match).resolve() for match in matches)


def _browser_test_files(frontend):
    with TemporaryDirectory(prefix="console-test-list-") as temporary:
        report = Path(temporary) / "playwright.json"
        env = os.environ | {
            "WORKBENCH_E2E_URL": "http://127.0.0.1:1",
            "PLAYWRIGHT_JSON_OUTPUT_FILE": str(report),
        }
        result = subprocess.run(
            (
                "npm",
                "run",
                "--silent",
                "test:e2e",
                "--",
                "--list",
                "--reporter=json",
            ),
            cwd=frontend,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode:
            raise ValueError(
                f"Playwright discovery failed: {result.stderr or result.stdout}"
            )
        data = json.loads(report.read_text())
    directory = Path(data["config"]["rootDir"])
    return {directory / suite["file"] for suite in data["suites"]}


def registered_web_tests(root):
    frontend = root / FRONTEND
    return {*_node_test_files(frontend), *_browser_test_files(frontend)}
