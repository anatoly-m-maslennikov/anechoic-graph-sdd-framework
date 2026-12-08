"""Report a bounded diagnostic summary and link to complete QA evidence."""

from collections import Counter
from contextlib import contextmanager, redirect_stderr, redirect_stdout
import json
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile


_FAILURE_CASE = re.compile(r"^(?:FAIL|ERROR): (.+)$")
_FAILURE_REASON = re.compile(
    r"^[A-Za-z_][A-Za-z0-9_.]*(?:Error|Exception): .+$"
)


def failure_excerpt(output):
    """Return one unittest failure heading and its exception summary."""
    lines = output.splitlines()
    hit = next(
        (
            (index, match[1])
            for index, line in enumerate(lines)
            if (match := _FAILURE_CASE.fullmatch(line))
        ),
        None,
    )
    if hit is None:
        return None
    index, test = hit
    for line in lines[index + 1 :]:
        if _FAILURE_CASE.fullmatch(line):
            break
        if _FAILURE_REASON.fullmatch(line):
            error_type, _, reason = line.partition(": ")
            return {
                "test": test[:160],
                "type": error_type,
                "reason": reason[:200],
            }
    return {"test": test[:160]}


def _findings(overview):
    findings = Counter()
    excerpts = {}
    for row in (*overview["checks"], *overview["tests"]):
        if row["result"] == "green":
            continue
        key = row["group"], row["path"], row["result"]
        findings[key] += 1
        if "failure_excerpt" in row:
            excerpts.setdefault(key, row["failure_excerpt"])
    rows = []
    for (group, path, result), count in sorted(findings.items())[:10]:
        row = {
            "group": group,
            "location": path,
            "result": result,
            "count": count,
        }
        if excerpt := excerpts.get((group, path, result)):
            row["failure"] = excerpt
        rows.append(row)
    return rows, max(0, len(findings) - len(rows))


def _summary(report, log):
    overview_path = Path(report["test_run_path"]) / "overview.json"
    overview = json.loads(overview_path.read_text(encoding="utf-8"))
    findings, omitted = _findings(overview)
    return {
        "outcome": report["status"],
        "phase": report["phase"],
        "step": report["step"],
        "run_id": report["run_id"],
        "candidate_image": report["candidate_image"],
        "exit_code": report["exit_code"],
        "tests_run": overview["tests_run"],
        "skipped": overview["skipped"],
        "errors": overview["errors"],
        "warnings": overview["warnings"],
        "findings": findings,
        "omitted_groups": omitted,
        "next_action": "inspect_evidence"
        if overview["result"] != "green"
        else None,
        "overview": str(overview_path),
        "report": report.get("report_path"),
        "log": log,
    }


def _report_result(report, log):
    stream = sys.stderr if report["exit_code"] else sys.stdout
    print(json.dumps(_summary(report, log)), file=stream, flush=True)


@contextmanager
def capture_report(directory, report):
    """Keep the full launcher output on disk in compact mode."""
    with NamedTemporaryFile(
        mode="w",
        dir=directory,
        prefix="suite-",
        suffix=".log",
        encoding="utf-8",
        delete=False,
    ) as log:
        try:
            with redirect_stdout(log), redirect_stderr(log):
                yield
        finally:
            log.flush()
            if "report_path" in report:
                _report_result(report, log.name)
