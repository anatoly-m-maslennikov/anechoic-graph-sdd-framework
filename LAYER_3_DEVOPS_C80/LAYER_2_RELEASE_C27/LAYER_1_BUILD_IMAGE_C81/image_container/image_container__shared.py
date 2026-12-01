"""Start and verify the selected Project's production container."""

from __future__ import annotations

from pathlib import Path
import re
import subprocess
import time

from ..release_assets import LocalReleaseError
from ..release_logs import archive_container_log
from ._release_container_diagnostics import (
    _blocking_probe,
    _ready_endpoint,
    _record_admission,
    _inspect_container,
    _note_failed_start,
    _run_label,
)
from ._release_container_runtime import _docker, _launch, _start_command
from release_runtime_settings.release_runtime_settings__shared import (
    runtime_timeout,
)

_STOPPED = {"created", "exited", "dead"}


def _wait_healthy(
    docker, container, root: Path, image: str, labels, port: int, evidence=None
) -> str:
    started = time.monotonic()
    while True:
        try:
            state = _inspect_container(
                docker, container, root, image, labels, port
            )
            if state.get("Running") is not True:
                raise LocalReleaseError("local-release-container-exited")
            health = state.get("Health", {}).get("Status")
            if health == "healthy":
                if evidence is not None:
                    timings = evidence.setdefault("startup_timings", {})
                    timings["runtime_ready_seconds"] = round(
                        time.monotonic() - started, 3
                    )
                    _record_admission(docker, container, timings)
                return _ready_endpoint(
                    evidence, container, root, image, labels, port
                )
            blocked = _blocking_probe(state)
            if blocked is not None:
                raise LocalReleaseError(
                    f"local-release-container-health-failed: {blocked}"
                )
            if health not in ("starting", "unhealthy"):
                raise LocalReleaseError(
                    "local-release-container-health-failed"
                )
        except (KeyError, TypeError, ValueError) as error:
            raise LocalReleaseError(
                "local-release-container-inspect-invalid"
            ) from error
        time.sleep(2)


def _labels(root, selection, fingerprint, run_id):
    result = {
        "org.anechoic.project": selection.instance_id,
        "org.anechoic.runtime.fingerprint": fingerprint,
        "org.anechoic.service": "mcp-http",
        "org.anechoic.control_root": selection.control_relative.as_posix(),
        "org.anechoic.host_project_root": str(root),
    }
    if run_id is not None:
        result["org.anechoic.local_release_run"] = _run_label(run_id)
    return result


def _find_release_container(docker, selection, run_id, *, timeout="request"):
    output = docker(
        "container",
        "ls",
        "--all",
        "--no-trunc",
        "--quiet",
        "--filter",
        f"label=org.anechoic.project={selection.instance_id}",
        "--filter",
        f"label=org.anechoic.local_release_run={_run_label(run_id)}",
        timeout=timeout,
    )
    if not output:
        return None
    if not re.fullmatch(r"[0-9a-f]{64}", output):
        raise LocalReleaseError("local-release-resume-container-ambiguous")
    return output


def find_release_container(root, selection, run_id, runner=None):
    return _find_release_container(_docker(root, runner), selection, run_id)


def _discard_failed_start(
    docker,
    failure,
    container,
    root,
    selection,
    image,
    labels,
    port,
    run_id,
    runner,
):
    force = container is not None
    if container is None and run_id is not None:
        try:
            container = _find_release_container(docker, selection, run_id)
        except LocalReleaseError:
            failure.add_note(
                "Candidate container discovery unavailable or ambiguous."
            )
    diagnostics = _note_failed_start(failure, docker, container, labels, port)
    if not diagnostics:
        return
    try:
        state = _inspect_container(
            docker,
            container,
            root,
            image,
            labels,
            port,
            timeout=runtime_timeout("request", mounted_folder=root),
        )
    except LocalReleaseError, AttributeError, KeyError, TypeError, ValueError:
        failure.add_note(
            f"Candidate container {container} retained: "
            "exact delivery identity unverified."
        )
        return
    if not force and (
        state.get("Running") is not False
        or state.get("Status") not in _STOPPED
    ):
        failure.add_note(
            f"Candidate container {container} retained: "
            "verified stopped state required."
        )
        return
    try:
        if state.get("Running") is True:
            docker("container", "stop", container)
            state = {}
        archive_container_log(
            root,
            run_id or "startup",
            container,
            image,
            state.get("ExitCode"),
            runner=runner,
            health_probes=(
                diagnostics.get("health_probes")
                if isinstance(diagnostics, dict)
                else None
            ),
        )
        docker("container", "rm", container)
    except (
        OSError,
        RuntimeError,
        TypeError,
        ValueError,
        subprocess.SubprocessError,
    ):
        failure.add_note(
            f"Candidate container {container} retained after log export or cleanup failure."
        )


def reconcile_release_container(
    root,
    selection,
    image,
    fingerprint,
    port,
    container,
    runner=None,
    *,
    run_id,
):
    """Keep a running candidate or remove its verified stopped instance."""
    if not isinstance(container, str) or not re.fullmatch(
        r"[0-9a-f]{64}", container
    ):
        raise LocalReleaseError("local-release-container-id-invalid")
    docker = _docker(root, runner)
    labels = _labels(root, selection, fingerprint, run_id)
    try:
        try:
            state = _inspect_container(
                docker, container, root, image, labels, port
            )
        except (AttributeError, KeyError, TypeError, ValueError) as error:
            raise LocalReleaseError(
                "local-release-container-inspect-invalid"
            ) from error
        if state.get("Running") is True:
            return container
        if (
            state.get("Running") is not False
            or state.get("Status") not in _STOPPED
        ):
            raise LocalReleaseError(
                "local-release-resume-container-unverified"
            )
        try:
            archive_container_log(
                root,
                run_id,
                container,
                image,
                state.get("ExitCode"),
                runner=runner,
            )
        except (
            OSError,
            RuntimeError,
            ValueError,
            subprocess.SubprocessError,
        ) as error:
            raise LocalReleaseError(
                "local-release-container-log-export-failed"
            ) from error
        docker("container", "rm", container)
        return None
    except LocalReleaseError as failure:
        _note_failed_start(failure, docker, container, labels, port)
        raise


def inspect_running_release_container(
    root, selection, image, fingerprint, port, container, runner=None
):
    """Check the exact production identity once without waiting or mutation."""
    _validated_container_input(root, selection, image, fingerprint, port)
    if not isinstance(container, str) or not re.fullmatch(
        r"[0-9a-f]{64}", container
    ):
        raise LocalReleaseError("local-release-container-id-invalid")
    state = _inspect_container(
        _docker(root, runner),
        container,
        root,
        image,
        _labels(root, selection, fingerprint, None),
        port,
    )
    return state.get("Running") is True


def verify_release_container(
    root,
    selection,
    image,
    fingerprint,
    port,
    container,
    runner=None,
    *,
    run_id=None,
    evidence=None,
):
    if not isinstance(container, str) or not re.fullmatch(
        r"[0-9a-f]{64}", container
    ):
        raise LocalReleaseError("local-release-container-id-invalid")
    docker = _docker(root, runner)
    labels = _labels(root, selection, fingerprint, run_id)
    try:
        return _wait_healthy(
            docker, container, root, image, labels, port, evidence
        )
    except BaseException as failure:
        _note_failed_start(failure, docker, container, labels, port)
        raise


def _validated_container_input(root, selection, image, fingerprint, port):
    if (
        not re.fullmatch(r"sha256:[0-9a-f]{64}", image)
        or not re.fullmatch(r"[0-9a-f]{64}", fingerprint)
        or not re.fullmatch(r"[0-9a-f]{64}", selection.instance_id)
        or type(port) is not int
        or not 1 <= port <= 65535
        or selection.root != root
        or not root.is_absolute()
        or "," in str(root)
    ):
        raise LocalReleaseError("local-release-container-input-invalid")
    control = selection.control_relative.as_posix()
    if (
        not control
        or control.startswith("/")
        or ".." in selection.control_relative.parts
    ):
        raise LocalReleaseError("local-release-container-input-invalid")
    return control


def _handle_start_failure(
    existing_container,
    docker,
    failure,
    container,
    root,
    selection,
    image,
    labels,
    port,
    run_id,
    runner,
):
    if existing_container is None:
        _discard_failed_start(
            docker,
            failure,
            container,
            root,
            selection,
            image,
            labels,
            port,
            run_id,
            runner,
        )
    else:
        _note_failed_start(failure, docker, container, labels, port)


def start_container(
    root: Path,
    selection,
    image: str,
    fingerprint: str,
    port: int,
    runner=None,
    *,
    existing_container: str | None = None,
    run_id: str | None = None,
    evidence: dict | None = None,
) -> str:
    """Start the image and return its health-checked loopback endpoint."""
    control = _validated_container_input(
        root, selection, image, fingerprint, port
    )
    labels = _labels(root, selection, fingerprint, run_id)
    docker = _docker(root, runner)
    container, launched = existing_container, None
    command = _start_command(
        root, selection, image, port, control, labels, existing_container
    )
    try:
        if container is None:
            container, launched = _launch(docker, command)
        endpoint = _wait_healthy(
            docker, container, root, image, labels, port, evidence
        )
        if launched is not None and evidence is not None:
            evidence["startup_timings"]["container_launch_seconds"] = launched
        return endpoint
    except BaseException as failure:
        _handle_start_failure(
            existing_container,
            docker,
            failure,
            container,
            root,
            selection,
            image,
            labels,
            port,
            run_id,
            runner,
        )
        raise
