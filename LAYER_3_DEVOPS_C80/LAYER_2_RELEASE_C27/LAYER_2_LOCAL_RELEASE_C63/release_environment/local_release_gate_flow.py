"""Assemble and execute the Local Release test-gate request."""

import json
from pathlib import Path
import re

from LAYER_1_BUILD_IMAGE_C81.LAYER_1_BUILD_IMAGE_C81__shared import (
    _project_path,
)


def _gate_arguments(values, gate, cwd, phase, engine, source_bound):
    argv = gate._gate_command(cwd, phase, engine, source_bound)
    if phase == "functional" and values["functional_fast"]:
        argv += ("--functional-suite", "fast")
    if phase in {"image", "image-tests"} and values["functional_fast"]:
        argv += ("--image-suite", "fast")
    if phase in {"image", "image-tests", "canary"}:
        if values["candidate_image"] is None:
            raise gate.LocalReleaseError(
                "local-release-candidate-image-invalid"
            )
        argv += ("--candidate-image", values["candidate_image"])
        values["verify"](values["package"], values["package_identity"])
    if phase in {"image", "canary", "dev-canary"}:
        argv += gate._canary_arguments(
            cwd,
            None if phase == "dev-canary" else values["package"],
            values["selection"],
            values["run_id"],
            values["canary_root"],
            values["canary_settings_sha256"],
        )
    if (
        phase == "dev-canary"
        and values["dev_canary_context"] is not None
        and (
            values["source_root"] is None
            or values["runner"] is not None
            or gate._source_dev_canary_context(cwd, engine)
        )
    ):
        argv += (
            "--dev-canary-context",
            json.dumps(values["dev_canary_context"]),
        )
    report = values["dev_canary_report"]
    if phase == "canary" and report and values["runner"] is None:
        if values["source_root"] is None or "--dev-canary-report" in (
            gate._source_suite_help(cwd, engine)
        ):
            argv += ("--dev-canary-report", str(report))
    return argv


def _gate_result(values, gate, phase, log_phase, result):
    if getattr(result, "returncode", 1) != 0:
        detail = values["failed_output"](
            values["root"],
            values["run_id"],
            result,
            log_path=values["log_paths"].get(log_phase),
        )
        if phase == "preflight":
            detail = f"{detail}\n{gate._PREFLIGHT_SETUP}"
        raise gate.LocalReleaseError(f"local-release-command-failed: {detail}")
    if phase in {"image", "canary"}:
        return gate._canary_endpoint(result.stdout)
    return None


def _retain_case_report(values, gate, cwd, result, context):
    marker = re.findall(r"(?m)^Test report: (.+)$", result.stdout or "")
    try:
        if len(marker) != 1:
            raise ValueError
        relative = Path(marker[0]).relative_to(cwd)
        if (
            relative.parent
            not in {
                Path(".anechoic_tmp/tests/reports"),
                Path(".anechoic_tmp/test_reports"),
            }
            or relative.suffix != ".json"
        ):
            raise ValueError
        path = _project_path(
            cwd, relative, label="dev-canary-report", require_exists=True
        )
        if not path.is_file():
            raise ValueError
        payload = path.read_bytes()
        report = json.loads(payload)
        if (
            report["run_id"] != values["run_id"]
            or report["phase"] != "dev-canary"
            or report["status"] != "passed"
            or report["case_revision"] != context["revision"]
            or report["case_scope"]["environment"] != context["environment"]
            or report["case_scope"]["target"] != context["target"]
        ):
            raise ValueError
        log = Path(values["log_paths"]["dev-canary"])
        target = _project_path(
            values["root"], log.with_suffix(".json"), label="dev-canary-report"
        )
        with target.open("xb") as output:
            output.write(payload)
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise gate.LocalReleaseError(
            "local-release-dev-canary-report-unverified"
        ) from error


def run_gate_flow(values, gate):
    root = values["root"]
    cwd = values["source_root"] or root
    source_bound = values["source_bound"] or values["source_root"] is not None
    engine = (
        cwd if source_bound else gate._ROOT
    ) / "LAYER_4_ENGINE_STUDIO_C14"
    phase = values["suite_phase"]
    log_phase = "image" if phase == "image-tests" else phase
    if (
        values["source_root"] is not None
        and values["runner"] is None
        and phase in {"image-tests", "canary"}
    ):
        phase = gate._source_image_phase(
            cwd, phase, engine, allow_combined=values["allow_combined_image"]
        )
    argv = _gate_arguments(values, gate, cwd, phase, engine, source_bound)
    result = gate._run_gate_command(
        root,
        cwd,
        values["run_id"],
        log_phase,
        argv,
        values["runner"],
        values["log_paths"],
        engine=engine,
        target=values["target"],
        named_file=values["named_file"],
        logged_process=values["logged_process"],
        log_directory=values["log_directory"],
        record_logs=values["record_logs"],
    )
    endpoint = _gate_result(values, gate, phase, log_phase, result)
    if values["runner"] is None and "--dev-canary-context" in argv:
        _retain_case_report(
            values, gate, cwd, result, values["dev_canary_context"]
        )
    return endpoint
