"""Test-gate commands for the direct local Release."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

from pydantic import BaseModel, ConfigDict, SkipValidation

from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    LocalReleaseError,
)

from .local_release_canary import canary_arguments, canary_endpoint

_ROOT = Path(__file__).resolve().parents[3]
_LOGS = Path(".anechoic_tmp/simple_local_release")
_SUITE = "FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/test_suite__pub.py"
_PREFLIGHT_SETUP = (
    "Prepare the pinned Engine test environment with release.py local --"
    "prepare-environment "
    "--project-root <source-checkout> --run-id <id>."
)


class GateRun(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    root: Path
    run_id: str
    runner: Callable | None
    # Keep the shared mapping used by the caller and its release journal.
    log_paths: SkipValidation[dict[str, str]]
    verify: Callable
    target: Callable
    named_file: Callable
    logged_process: Callable
    failed_output: Callable
    record_logs: Callable | None = None
    log_directory: Path | None = None


class GateSource(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    project: Path
    engine: Path
    source_bound: bool
    probe_help: bool
    canary_root: Path | None
    canary_settings_sha256: SkipValidation[str | None]


def _gate_source(
    gate,
    source_root,
    source_bound,
    canary_root,
    canary_settings_sha256,
):
    cwd = source_root or gate.root
    source_bound = source_bound or source_root is not None
    return GateSource(
        project=cwd,
        engine=(cwd if source_bound else _ROOT) / "LAYER_4_ENGINE_STUDIO_C14",
        source_bound=source_bound,
        probe_help=source_root is not None and gate.runner is None,
        canary_root=canary_root,
        canary_settings_sha256=canary_settings_sha256,
    )


def _gate_command(root, suite_phase, engine, source_bound):
    if source_bound or suite_phase == "preflight":
        argv = (str(engine / ".venv-dev/bin/python"), "-P", "-B", "-u")
    else:
        environment = (
            _ROOT / "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine"
        )
        argv = (
            "uv",
            "run",
            "--project",
            str(environment),
            "--locked",
            "--python",
            "3.14",
            "--managed-python",
            "--no-env-file",
            "--all-groups",
            "python",
            "-P",
            "-B",
            "-u",
        )
    script = (*argv, str(engine / _SUITE))
    if suite_phase is None:
        return (*script, "--help")
    return (*script, "--project-root", str(root), "--phase", suite_phase)


def _test_environment(engine):
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in {"PYTHONHOME", "VIRTUAL_ENV", "PYTHONPATH"}
    }
    venv = engine / ".venv-dev"
    env.update(PYTHONPATH=str(engine), UV_PROJECT_ENVIRONMENT=str(venv))
    env["PATH"] = os.pathsep.join(
        (str(venv / "bin"), env.get("PATH", os.defpath))
    )
    env.setdefault(
        "ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY",
        str(engine.parent / ".anechoic_tmp/workbench/extensions"),
    )
    return env


def _source_image_phase(root, suite_phase, engine):
    argv = _gate_command(root, None, engine, True)
    try:
        result = subprocess.run(
            argv,
            cwd=root,
            env=_test_environment(engine),
            text=True,
            capture_output=True,
            timeout=30,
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
    phase_option = re.search(
        r"(?m)^[ \t]*--phase[ \t]+\{([^}]+)\}", result.stdout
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
        return "image"
    raise LocalReleaseError(
        "local-release-source-test-suite-phase-unsupported"
    )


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


def _run_gate_command(gate, source, suite_phase, argv):
    runner = gate.runner
    cwd = source.project
    if runner is not None and gate.log_directory is None:
        return _injected_gate(runner, argv, cwd)
    with _open_log(
        gate.root,
        gate.log_directory,
        gate.run_id,
        suite_phase,
        gate.target,
        gate.named_file,
    ) as log:
        gate.log_paths[suite_phase] = (
            Path(log.name).relative_to(gate.root).as_posix()
        )
        if gate.record_logs is not None:
            gate.record_logs(gate.log_paths)
        print(
            f"Local release tests; output log: {gate.log_paths[suite_phase]}",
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
        return _run_logged_gate(gate, source, suite_phase, argv, log)


def _run_logged_gate(gate, source, suite_phase, argv, log):
    try:
        env = _test_environment(source.engine)
        if suite_phase == "functional":
            env.update(
                ANECHOIC_FUNCTIONAL_HISTORY_ROOT=str(gate.root),
                ANECHOIC_FUNCTIONAL_SAMPLE_SEED=gate.run_id,
            )
            if "--functional-suite" in argv:
                env.setdefault("ANECHOIC_TEST_FANOUT", "3")
        return gate.logged_process(argv, source.project, log, env=env)
    except OSError as error:
        guidance = (
            f" {argv[0]}. {_PREFLIGHT_SETUP}"
            if suite_phase == "preflight" or argv[0] != "uv"
            else ""
        )
        raise LocalReleaseError(
            f"local-release-command-unavailable:{guidance}"
        ) from error


def _gate_arguments(
    gate,
    source,
    suite_phase,
    candidate_image,
    package,
    package_identity,
    selection,
    functional_fast,
):
    if source.probe_help and suite_phase in {"image-tests", "canary"}:
        suite_phase = _source_image_phase(
            source.project, suite_phase, source.engine
        )
    argv = _gate_command(
        source.project, suite_phase, source.engine, source.source_bound
    )
    if suite_phase == "functional" and functional_fast:
        argv += ("--functional-suite", "fast")
    if suite_phase in {"image", "image-tests", "canary"} and functional_fast:
        argv += ("--image-suite", "fast")
    if suite_phase in {"image", "image-tests", "canary"}:
        if candidate_image is None:
            raise LocalReleaseError("local-release-candidate-image-invalid")
        argv += ("--candidate-image", candidate_image)
        gate.verify(package, package_identity)
    if suite_phase in {"image", "canary"}:
        argv += canary_arguments(
            source.project,
            package,
            selection,
            gate.run_id,
            source.canary_root,
            source.canary_settings_sha256,
        )
    return suite_phase, argv


def run_gate(
    gate,
    suite_phase,
    candidate_image,
    package,
    package_identity,
    selection,
    *,
    source_root=None,
    source_bound=False,
    canary_root=None,
    canary_settings_sha256=None,
    functional_fast=False,
):
    source = _gate_source(
        gate, source_root, source_bound, canary_root, canary_settings_sha256
    )
    log_phase = "image" if suite_phase == "image-tests" else suite_phase
    suite_phase, argv = _gate_arguments(
        gate,
        source,
        suite_phase,
        candidate_image,
        package,
        package_identity,
        selection,
        functional_fast,
    )
    result = _run_gate_command(gate, source, log_phase, argv)
    if getattr(result, "returncode", 1) != 0:
        detail = gate.failed_output(
            gate.root,
            gate.run_id,
            result,
            log_path=gate.log_paths.get(log_phase),
        )
        if suite_phase == "preflight":
            detail = f"{detail}\n{_PREFLIGHT_SETUP}"
        raise LocalReleaseError(f"local-release-command-failed: {detail}")
    if suite_phase in {"image", "canary"}:
        return canary_endpoint(result.stdout)
    return None
