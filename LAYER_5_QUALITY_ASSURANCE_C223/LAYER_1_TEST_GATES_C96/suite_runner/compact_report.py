"""Report a bounded diagnostic summary and link to complete QA evidence."""

from collections import Counter
from contextlib import contextmanager, redirect_stderr, redirect_stdout
import json
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile


def _summary(report, log):
    overview_path = Path(report["test_run_path"]) / "overview.json"
    overview = json.loads(overview_path.read_text(encoding="utf-8"))
    findings = Counter(
        (row["group"], row["path"], row["result"])
        for row in (*overview["checks"], *overview["tests"])
        if row["result"] != "green"
    )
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
        "findings": [
            {
                "group": group,
                "location": path,
                "result": result,
                "count": count,
            }
            for (group, path, result), count in sorted(findings.items())[:10]
        ],
        "omitted_groups": max(0, len(findings) - 10),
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
