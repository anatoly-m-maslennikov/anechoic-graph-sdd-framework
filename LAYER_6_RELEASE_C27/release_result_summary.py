"""Select the result and authoritative evidence pointers for Local Release."""

from contextlib import redirect_stderr
import json
from tempfile import NamedTemporaryFile


def summarize(result):
    evidence = result.get("evidence") or {}
    summary = {
        key: result[key]
        for key in (
            "outcome",
            "release_outcome",
            "run_id",
            "project_root",
            "source_root",
            "target_root",
            "docker_context",
            "next_phase",
            "working_phase",
            "completed_phases",
            "delivery_started",
            "failed_step",
            "error_type",
            "last_failure",
            "report_path",
            "receipt_path",
            "test_log_path",
            "test_log_paths",
            "abort_requested",
            "superseded",
            "endpoint",
            "effects",
        )
        if key in result
    }
    summary.update(
        source_revision=evidence.get(
            "accepted_source_sha", result.get("source_revision")
        ),
        image_build_revision=evidence.get("image_build_sha"),
        image_id=evidence.get("image_id", result.get("image_id")),
    )
    if "test_gates" in evidence:
        summary["gates"] = {
            phase: "verified"
            if phase in evidence.get("verified_phases", {})
            else "unverified"
            for phase in evidence["test_gates"]
        }
    if result.get("error"):
        summary["error"] = str(result["error"])[:300]
    return summary


def _logged_result(log, dispatch):
    result = None
    try:
        with log, redirect_stderr(log):
            result = dispatch()
            log.write(json.dumps(result, ensure_ascii=False) + "\n")
    except OSError as error:
        if result is None:
            raise
        return {**summarize(result), "log_error": str(error)}
    return summarize(result)


def run_compact(arguments, dispatch):
    try:
        log = NamedTemporaryFile(
            mode="w",
            prefix="anechoic-release-cli-",
            suffix=".log",
            encoding="utf-8",
            delete=False,
        )
    except OSError as error:
        return {
            "outcome": "failed",
            "run_id": arguments.run_id,
            "failed_step": "cli_log",
            "error_type": type(error).__name__,
            "error": str(error),
        }
    summary = _logged_result(log, dispatch)
    summary.setdefault("run_id", arguments.run_id)
    return {**summary, "log": log.name}
