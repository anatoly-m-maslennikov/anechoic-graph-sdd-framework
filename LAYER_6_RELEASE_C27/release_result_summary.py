"""Select the result and authoritative evidence pointers for Local Release."""


def summarize(result):
    evidence = result.get("evidence") or {}
    summary = {
        key: result[key]
        for key in (
            "outcome",
            "release_outcome",
            "run_id",
            "next_phase",
            "working_phase",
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
