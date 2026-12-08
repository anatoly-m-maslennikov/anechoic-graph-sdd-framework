"""Test-gate commands for the direct local Release."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

from LAYER_1_BUILD_IMAGE_C81.LAYER_1_BUILD_IMAGE_C81__shared import (
    LocalReleaseError,
)

from LAYER_1_TEST_GATES_C96.LAYER_1_TEST_GATES_C96__shared import (
    gate_command as _gate_command,
)
from .local_release_gate_flow import run_gate_flow
from release_runtime_settings.release_runtime_settings__shared import (
    runtime_timeout,
)

_ROOT = Path(__file__).resolve().parents[3]
_LOGS = Path(".anechoic_tmp/simple_local_release")
_PREFLIGHT_SETUP = (
    "Prepare the pinned Host Test environment with release.py local "
    "--prepare-environment "
    "--project-root <source-checkout> --run-id <id>."
)


def _test_environment(engine):
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in {"PYTHONHOME", "VIRTUAL_ENV", "PYTHONPATH"}
    }
    env.pop("UV_COMPILE_BYTECODE", None)
    env.pop("ANECHOIC_ATOM_INGEST", None)
    env.pop("ANECHOIC_ATOM_WATCHER", None)
    env.pop("ANECHOIC_C61_CAPTURE_BIN", None)
    venv = engine / ".venv-dev"
    env.update(PYTHONPATH=str(engine), UV_PROJECT_ENVIRONMENT=str(venv))
    env["PYTHONPYCACHEPREFIX"] = str(
        engine.parent / ".anechoic_tmp/python/bytecode"
    )
    env["PATH"] = os.pathsep.join(
        (str(venv / "bin"), env.get("PATH", os.defpath))
    )
    env.setdefault(
        "ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY",
        str(engine.parent / ".anechoic_tmp/workbench/extensions"),
    )
    return env


def _source_suite_help(root, engine):
    argv = _gate_command(root, None, engine, True)
    try:
        result = subprocess.run(
            argv,
            cwd=root,
            env=_test_environment(engine),
            text=True,
            capture_output=True,
            timeout=runtime_timeout("request"),
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise LocalReleaseError(
            f"local-release-source-test-suite-help-failed: {_PREFLIGHT_SETUP}"
        ) from error
    if result.returncode != 0:
        raise LocalReleaseError(
            f"local-release-source-test-suite-help-failed: {_PREFLIGHT_SETUP}"
        )
    return result.stdout


def _source_dev_canary_context(root, engine):
    return (
        re.search(
            r"(?m)^[ \t]*--dev-canary-context(?:[ \t]|$)",
            _source_suite_help(root, engine),
        )
        is not None
    )


def _source_image_phase(root, suite_phase, engine, *, allow_combined=True):
    phase_option = re.search(
        r"(?m)^[ \t]*--phase[ \t]+\{([^}]+)\}",
        _source_suite_help(root, engine),
    )
    choices = (
        {choice.strip() for choice in phase_option[1].split(",")}
        if phase_option
        else set()
    )
    split = {"image-tests", "canary"}
    if split <= choices:
        return suite_phase
    if "image" in choices and split.isdisjoint(choices):
        if allow_combined:
            return "image"
        raise LocalReleaseError(
            "local-release-source-test-suite-requires-both-image-switches"
        )
    raise LocalReleaseError(
        "local-release-source-test-suite-phase-unsupported"
    )


def _canary_arguments(
    root, package, selection, run_id, canary_root, settings_sha256
):
    project = canary_root or root
    project_mcp = selection.parameters.get("project_mcp", {})
    blacklist = (
        project_mcp.get("tool_blacklist", ())
        if isinstance(project_mcp, dict)
        else None
    )
    if not isinstance(blacklist, (tuple, list)) or any(
        not isinstance(name, str) for name in blacklist
    ):
        raise LocalReleaseError("local-release-canary-selection-invalid")
    handoff = {
        "control_root": selection.control_relative.as_posix(),
        "manifest_path": selection.manifest_path.relative_to(
            project
        ).as_posix(),
        "manifest_ref": selection.manifest_ref,
        "manifest_sha256": selection.manifest_sha256,
        "project_name": selection.project_name,
        "project_prefix": selection.project_prefix,
        "query_enabled": "query_run" not in blacklist,
    }
    if project != root:
        if settings_sha256 is not None and (
            not isinstance(settings_sha256, str)
            or re.fullmatch(r"[0-9a-f]{64}", settings_sha256) is None
        ):
            raise LocalReleaseError("local-release-canary-selection-invalid")
        handoff["runtime_settings_sha256"] = settings_sha256
    arguments = (
        *(("--canary-package", str(package)) if package is not None else ()),
        "--run-id",
        run_id,
        "--canary-selection",
        json.dumps(handoff, sort_keys=True),
    )
    if project != root:
        arguments += ("--canary-project-root", str(project))
    return arguments


def _open_log(root, log_directory, run_id, suite_phase, target, named_file):
    relative = log_directory or _LOGS
    if not relative.is_relative_to(_LOGS) or ".." in relative.parts:
        raise LocalReleaseError("local-release-test-log-directory-invalid")
    directory = target(root, relative, label="test-log")
    directory.mkdir(parents=True, exist_ok=True)
    return named_file(
        mode="w+b",
        prefix=f"{run_id}-{suite_phase}-tests-",
        suffix=".log",
        dir=directory,
        delete=False,
    )


def _injected_gate(runner, argv, cwd):
    try:
        return runner(argv, cwd)
    except OSError as error:
        raise LocalReleaseError("local-release-command-unavailable") from error


def _run_gate_command(
    root,
    cwd,
    run_id,
    suite_phase,
    argv,
    runner,
    log_paths,
    *,
    engine,
    target,
    named_file,
    logged_process,
    log_directory,
    record_logs,
):
    if runner is not None and log_directory is None:
        return _injected_gate(runner, argv, cwd)
    with _open_log(
        root, log_directory, run_id, suite_phase, target, named_file
    ) as log:
        log_paths[suite_phase] = Path(log.name).relative_to(root).as_posix()
        if record_logs is not None:
            record_logs(log_paths)
        print(
            f"Local release tests; output log: {log_paths[suite_phase]}",
            file=sys.stderr,
            flush=True,
        )
        if runner is not None:
            result = _injected_gate(runner, argv, cwd)
            for output in (result.stdout, result.stderr):
                if output:
                    log.write(
                        output
                        if isinstance(output, bytes)
                        else output.encode("utf-8")
                    )
            return result
        return _logged_gate(
            root, cwd, run_id, suite_phase, argv, engine, log, logged_process
        )


def _logged_gate(
    root, cwd, run_id, suite_phase, argv, engine, log, logged_process
):
    try:
        env = _test_environment(engine)
        env["ANECHOIC_TEST_RUN_ROOT"] = str(root)
        env["ANECHOIC_TEST_OUTPUT"] = "verbose"
        if suite_phase == "functional":
            env.update(
                ANECHOIC_FUNCTIONAL_HISTORY_ROOT=str(root),
                ANECHOIC_FUNCTIONAL_SAMPLE_SEED=run_id,
            )
            if "--functional-suite" in argv:
                env.setdefault("ANECHOIC_TEST_FANOUT", "3")
        return logged_process(argv, cwd, log, env=env)
    except OSError as error:
        guidance = (
            f" {argv[0]}. {_PREFLIGHT_SETUP}"
            if suite_phase == "preflight" or argv[0] != "uv"
            else ""
        )
        raise LocalReleaseError(
            f"local-release-command-unavailable:{guidance}"
        ) from error


def run_gate(
    root,
    suite_phase,
    candidate_image,
    package,
    package_identity,
    selection,
    run_id,
    runner,
    log_paths,
    *,
    verify,
    target,
    named_file,
    logged_process,
    failed_output,
    source_root=None,
    source_bound=False,
    canary_root=None,
    log_directory=None,
    canary_settings_sha256=None,
    record_logs=None,
    functional_fast=False,
    allow_combined_image=True,
    dev_canary_context=None,
    dev_canary_report=None,
):
    return run_gate_flow(locals(), sys.modules[__name__])


def _canary_endpoint(output):
    observed = re.findall(
        (
            "(?m)^ANECHOIC_CANARY_ENDPOINT (http://127\\.0\\.0\\.1:([1-9][0-9]"
            "{0,4})/anechoic/mcp)$"
        ),
        output,
    )
    if len(observed) != 1 or int(observed[0][1]) > 65535:
        raise LocalReleaseError("local-release-canary-endpoint-invalid")
    return observed[0][0]
