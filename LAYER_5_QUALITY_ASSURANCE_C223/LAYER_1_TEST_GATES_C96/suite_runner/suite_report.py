"""Persist one structured report for each Test Suite command."""

from collections import Counter
from contextlib import contextmanager, nullcontext
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile, mkdtemp
from time import monotonic

from ._report_paths import owned_temporary_root
from .compact_report import capture_report, failure_excerpt


@contextmanager
def suite_report(root, arguments):
    if arguments.phase == "functional" and os.environ.get(
        "ANECHOIC_FUNCTIONAL_HISTORY_ROOT"
    ):
        from .functional_history import history_roots

        root = history_roots(root)[-1]
    directory = owned_temporary_root(root, "test_reports")
    run_root = Path(os.environ.pop("ANECHOIC_TEST_RUN_ROOT", str(root)))
    runs = owned_temporary_root(run_root, "test_runs")
    started = datetime.now(timezone.utc)
    clock = monotonic()
    report = {
        "started_at": started.isoformat(),
        "phase": arguments.phase,
        "test_modules": arguments.test_modules,
        "required": arguments.required,
        "candidate_image": arguments.candidate_image,
        "run_id": arguments.run_id,
        "step": "validate",
        "exit_code": 1,
        "selected_modules": 0,
        "modules": [],
    }
    capture = capture_report if getattr(arguments, "compact", False) else None
    with capture(directory, report) if capture else nullcontext():
        try:
            yield report
        except KeyboardInterrupt:
            report["exit_code"] = 130
            raise
        except Exception as error:
            report["error"] = str(error)
            raise
        finally:
            _write_test_run(runs, started, report)
            _write_report(directory, started, clock, report)


def record_module(modules, path, result):
    successful, count, skips, stdout, stderr, elapsed, diagnostic = result
    print(f"Test module FINISH: {path}", flush=True)
    print(stdout, end="", flush=True)
    print(stderr, end="", file=sys.stderr, flush=True)
    if diagnostic is not None:
        print(
            f"Test module failed: {path}: {diagnostic}",
            file=sys.stderr,
            flush=True,
        )
    print(f"Module time: {path}: {elapsed:.3f}s", flush=True)
    entry = {
        "path": path,
        "status": "passed" if successful else "failed",
        "tests_run": count,
        "skipped": skips,
        "elapsed_seconds": round(elapsed, 3),
    }
    marker = "ANECHOIC_TEST_METRICS "
    for line in stdout.splitlines():
        if line.startswith(marker):
            try:
                metrics = json.loads(line[len(marker) :])
            except json.JSONDecodeError as error:
                entry["metrics_error"] = str(error)
                print(
                    f"Invalid test metrics: {path}: {error}",
                    file=sys.stderr,
                    flush=True,
                )
            else:
                entry.setdefault("metrics", []).append(metrics)
    entry.update(stdout=stdout, stderr=stderr)
    if not successful:
        entry["error"] = diagnostic
        if excerpt := failure_excerpt(stderr + "\n" + stdout):
            entry["failure_excerpt"] = excerpt
    modules.append(entry)


def _json_file(path, data):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")


def _artifacts(group, entry, severity, names):
    stem = Path(entry["path"]).stem
    name = stem
    number = 1
    while name.casefold() in names:
        number += 1
        name = f"{stem}-{number}"
    names.add(name.casefold())
    payload = {
        key: value
        for key, value in entry.items()
        if key not in {"stdout", "stderr"}
    }
    if "result" not in payload:
        payload["result"] = (
            "green"
            if entry["status"] == "passed"
            else ("yellow" if severity == "warning" else "red")
        )
    payload.update(test=name, severity=severity, group=group.name)
    _json_file(group / f"{name}.json", payload)
    with (group / f"{name}.log").open("x", encoding="utf-8") as stream:
        stream.write("[stdout]\n" + entry.get("stdout", ""))
        stream.write("\n[stderr]\n" + entry.get("stderr", ""))
    if entry.get("status") != "failed":
        entry.pop("stdout", None)
        entry.pop("stderr", None)
    return payload


def _write_test_run(runs, started, report):
    run = Path(mkdtemp(prefix=f"{started:%y-%m-%d_%H-%M}-", dir=runs))
    report["test_run_path"] = str(run)
    phase = report["phase"]
    if phase in {"", ".", ".."} or Path(phase).name != phase:
        raise ValueError("invalid test group")
    group = run / phase
    group.mkdir()
    severity = report.get("static_test_severity", "error")
    names = set()
    tests = [
        _artifacts(group, row, severity, names)
        for row in (*report["modules"], *_case_results(report))
    ]
    checks = _check_artifacts(run, report.get("static_check_results", []))
    if (
        not tests
        and not checks
        and phase in {"preflight", "console", "canary"}
    ):
        checks.append(_phase_artifacts(group, report, names))
    levels = Counter(row["result"] for row in (*tests, *checks))
    errors = max(levels["red"], int(report["exit_code"] != 0))
    result = "red" if errors else ("yellow" if levels["yellow"] else "green")
    overview = run / "overview.json"
    _json_file(
        overview,
        {
            "started_at": report["started_at"],
            "run_id": run.name.rsplit("-", 1)[-1],
            "release_run_id": report["run_id"],
            "group": phase,
            "step": report["step"],
            "error": report.get("error"),
            "result": result,
            "exit_code": report["exit_code"],
            "warnings": levels["yellow"],
            "errors": errors,
            "tests_run": sum(test["tests_run"] for test in tests),
            "skipped": sum(test["skipped"] for test in tests),
            "failed_modules": sum(
                module["status"] == "failed" for module in report["modules"]
            ),
            "checks": checks,
            "tests": tests,
        },
    )
    print(f"Test run overview: {overview}", file=sys.stderr, flush=True)


def _case_results(report):
    for group in ("mcp_cases", "browser_cases"):
        for name, case in report.get(group, {}).items():
            status = case["status"]
            yield {
                **case,
                "path": f"{group}-{Path(name).name}",
                "tests_run": int(status != "blocked"),
                "skipped": int(status == "blocked"),
                "result": "green" if status == "passed" else "red",
                "stderr": case.get("detail", ""),
            }
    if api := report.get("api"):
        yield {
            **api,
            "path": "api",
            "tests_run": 1,
            "skipped": 0,
            "stderr": api.get("error", ""),
        }


def _phase_artifacts(group, report, names):
    error = report.get("error") or ""
    return _artifacts(
        group,
        {
            "path": group.name,
            "result": "red" if report["exit_code"] else "green",
            "exit_code": report["exit_code"],
            "step": report["step"],
            "error": error or None,
            "stderr": error,
        },
        "error",
        names,
    )


def _check_artifacts(run, rows):
    names = {}
    checks = []
    for row in rows:
        group = run / row["group"]
        if group not in names:
            group.mkdir(exist_ok=True)
            names[group] = set()
        checks.append(_artifacts(group, row, row["severity"], names[group]))
    return checks


def _write_report(directory, started, clock, report):
    modules = report["modules"]
    report["tests_run"] = sum(module["tests_run"] for module in modules)
    report["skipped"] = sum(module["skipped"] for module in modules)
    report["failed_modules"] = sum(
        module["status"] == "failed" for module in modules
    )
    report["elapsed_seconds"] = round(monotonic() - clock, 3)
    report["status"] = {0: "passed", 130: "interrupted"}.get(
        report["exit_code"], "failed"
    )
    prefix = f"{started:%Y-%m-%d_%H-%M-%SZ}-{report['phase']}-"
    with NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=directory,
        prefix=prefix,
        suffix=".tmp",
        delete=False,
    ) as output:
        json.dump(report, output, indent=2)
        output.write("\n")
    path = Path(output.name).with_suffix(".json")
    Path(output.name).rename(path)
    report["report_path"] = str(path)
    print(f"Test report: {path}", file=sys.stderr, flush=True)
