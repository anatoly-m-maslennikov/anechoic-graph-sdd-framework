"""Run the locked Workbench browser suite on the host."""

import json
import os
import subprocess
from pathlib import Path

FRONTEND = Path(
    "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/"
    "FEATURE_IWE_CONSOLE_FRONTEND"
)
CONFIG = "FEATURE_IWE_CONSOLE_FRONTEND__tests/playwright.config.ts"


def prepare_browser(source: Path) -> None:
    """Build the frontend after Release Preflight verifies the lockfile."""
    frontend = source / FRONTEND
    subprocess.run(("npm", "run", "build"), cwd=frontend, check=True)


def _cases(suites):
    for suite in suites:
        yield from suite.get("specs", [])
        yield from _cases(suite.get("suites", []))


def _outcome(spec):
    tests = spec["tests"]
    results = [result for test in tests for result in test["results"]]
    if any(test["status"] in ("unexpected", "flaky") for test in tests):
        status = "failed"
    elif not results or any(test["status"] == "skipped" for test in tests):
        status = "blocked"
    else:
        status = "passed"
    details = [
        attachment["path"]
        for result in results
        for attachment in result.get("attachments", [])
        if attachment.get("name") == "trace" and attachment.get("path")
    ]
    return {
        "status": status,
        **({"detail": "\n".join(details)} if details else {}),
    }


def _playwright(source, base_url, output, unresolved, graph_enabled, project):
    last_run = output / f"{project}-last-run.json"
    report_path = output / f"{project}.json"
    report_path.unlink(missing_ok=True)
    command = [
        "./node_modules/.bin/playwright",
        "test",
        "--config",
        CONFIG,
        "--project",
        project,
        "--workers",
        "2" if project == "workspaces" else "1",
        "--reporter=json",
        "--trace=retain-on-failure",
        "--output",
        str(output / f"{project}-results"),
        "--last-failed-file",
        str(last_run),
    ]
    if unresolved:
        last_run.write_text(
            json.dumps({"failedTests": unresolved}), encoding="utf-8"
        )
        command.extend(("--last-failed", "--pass-with-no-tests"))
    env = {
        **os.environ,
        "WORKBENCH_E2E_URL": base_url,
        "WORKBENCH_LIFECYCLE_E2E": "1",
        "WORKBENCH_REALIZATION_GRAPH": "1" if graph_enabled else "0",
        "PLAYWRIGHT_BROWSERS_PATH": str(
            source / ".anechoic_tmp/workbench/playwright-browsers"
        ),
        "PLAYWRIGHT_JSON_OUTPUT_FILE": str(report_path),
    }
    result = subprocess.run(
        command, cwd=source / FRONTEND, env=env, check=False
    )
    if not report_path.exists():
        raise RuntimeError(
            f"Playwright did not produce a report (exit {result.returncode})"
        )
    return result.returncode, json.loads(
        report_path.read_text(encoding="utf-8")
    )


def run_browser(
    source: Path,
    base_url: str,
    output: Path,
    prior: dict,
    *,
    graph_enabled=True,
) -> dict:
    """Run all cases, or only unresolved cases from a prior explicit run."""
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    unresolved = [
        key for key, value in prior.items() if value["status"] != "passed"
    ]
    if prior and not unresolved:
        return dict(prior)
    runs = [
        _playwright(
            source, base_url, output, unresolved, graph_enabled, project
        )
        for project in ("workspaces", "project")
    ]
    cases = _browser_outcomes(runs)
    if prior and set(cases) != set(unresolved):
        raise RuntimeError("Playwright did not run every unresolved case")
    return {**prior, **cases}


def _browser_outcomes(runs):
    errors = [
        error for _, report in runs for error in report.get("errors", [])
    ]
    if errors:
        raise RuntimeError(f"Playwright could not complete: {errors}")
    observed = {}
    for returncode, report in runs:
        cases = {
            spec["id"]: _outcome(spec) for spec in _cases(report["suites"])
        }
        if returncode and all(
            item["status"] == "passed" for item in cases.values()
        ):
            raise RuntimeError(f"Playwright exited with status {returncode}")
        observed.update(cases)
    if not observed:
        raise RuntimeError("Playwright ran no browser cases")
    return observed
