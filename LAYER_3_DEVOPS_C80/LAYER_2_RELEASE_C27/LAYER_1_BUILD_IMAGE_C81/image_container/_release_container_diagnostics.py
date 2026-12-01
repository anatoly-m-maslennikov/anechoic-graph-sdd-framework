"""Inspect container identity and record safe startup diagnostics."""

from hashlib import sha256
import json
import re

from ..release_assets import LocalReleaseError
from release_runtime_settings.release_runtime_settings__shared import (
    runtime_timeout,
)


_DIAGNOSTIC_STATE = (
    '{"id":{{json .Id}},"labels":{{json .Config.Labels}},'
    '"status":{{json .State.Status}},"running":{{json .State.Running}},'
    '"exit_code":{{json .State.ExitCode}},'
    '"oom_killed":{{json .State.OOMKilled}},'
    '"health":{{if .State.Health}}'
    "{{json .State.Health.Status}}{{else}}null{{end}},"
    '"health_probes":{{if .State.Health}}'
    "{{json .State.Health.Log}}{{else}}null{{end}},"
    '"memory_limit_bytes":{{json .HostConfig.Memory}},'
    '"nano_cpus":{{json .HostConfig.NanoCpus}}}'
)

_LOG_FIELDS = (
    "severity",
    "event",
    "component",
    "operation",
    "outcome",
    "code",
    "exception_class",
)
_ADMISSION = re.compile(
    r"(?m)^Workbench INFO database_edit operation=(\w+) table=projection "
    r"row_count=\d+ elapsed_ms=(\d+(?:\.\d+)?)\b"
)


_TIMESTAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]{1,9})?(?:Z|[+-][0-9]{2}:[0-9]{2})"
)
_PROBE_TIMEOUT = r"Health check exceeded timeout \([0-9]{1,3}s\)"
_SAFE_PROBE_LINES = frozenset(
    {
        "ANECHOIC_HEALTH_HTTP_STARTED",
        "ANECHOIC_HEALTH_HTTP_CONNECT_FAILED",
        "ANECHOIC_HEALTH_HTTP_TIMED_OUT",
        "ANECHOIC_HEALTH_HTTP_RESPONDED",
        "ANECHOIC_HEALTH_MCP_PROBE",
        "ANECHOIC_HEALTH_MCP_INITIALIZE_STARTED",
        "ANECHOIC_HEALTH_MCP_PING_STARTED",
        "ANECHOIC_HEALTH_MCP_PING_COMPLETED",
        "RuntimeError: MCP service is not ready",
        "RuntimeError: ANECHOIC_HEALTH_BLOCKED: runtime degraded",
        "RuntimeError: ANECHOIC_HEALTH_BLOCKED: MCP initialization or ping failed",
    }
)


def _record_admission(docker, container, timings):
    try:
        output = docker("logs", "--tail", "40", container, include_stderr=True)
    except LocalReleaseError:
        return
    if match := _ADMISSION.search(output):
        operation, elapsed = match.groups()
        timings["projection_operation"] = operation
        timings["database_admission_seconds"] = round(float(elapsed) / 1000, 3)


def _ready_endpoint(evidence, container, root, image, labels, port):
    endpoint = f"http://127.0.0.1:{port}/anechoic/mcp"
    if evidence is not None:
        evidence.update(
            container_id=container,
            image_id=image,
            project_root=str(root),
            port=port,
            fingerprint=labels["org.anechoic.runtime.fingerprint"],
            project_instance=labels["org.anechoic.project"],
            control_root=labels["org.anechoic.control_root"],
            endpoint=endpoint,
            readiness="healthy",
        )
    return endpoint


def _blocking_probe(state):
    checks = state.get("Health", {}).get("Log") or []
    if not checks:
        return None
    output = checks[-1].get("Output", "")
    if (
        state["Health"].get("Status") == "unhealthy"
        and "ANECHOIC_HEALTH_MCP_PROBE" in output
    ):
        return "MCP initialization or ping failed"
    if checks[-1].get("ExitCode") in (126, 127):
        return output.strip() or "probe executable unavailable"
    for line in output.splitlines():
        if line.startswith(("ImportError:", "ModuleNotFoundError:")):
            return line
        if line.startswith("RuntimeError: ANECHOIC_HEALTH_BLOCKED: "):
            return line.partition("ANECHOIC_HEALTH_BLOCKED: ")[2]
    return None


def _inspect_container(
    docker, container, root, image, labels, port, *, timeout="request"
):
    row = json.loads(
        docker(
            "container",
            "inspect",
            "--format",
            "{{json .}}",
            container,
            timeout=timeout,
        )
    )
    state, config = row["State"], row["Config"]
    if state.get("Running") is True:
        ports = row["NetworkSettings"]["Ports"]
    else:
        ports = row["HostConfig"]["PortBindings"]
    mounts = row["Mounts"]
    if (
        row["Id"] != container
        or row["Image"] != image
        or any(
            config["Labels"].get(key) != value for key, value in labels.items()
        )
        or ports["8092/tcp"]
        != [{"HostIp": "127.0.0.1", "HostPort": str(port)}]
        or not any(
            m.get("Type") == "volume"
            and m.get("Name") == "anechoic-framework-db"
            and m.get("Destination") == "/var/lib/anechoic"
            and m.get("RW") is True
            for m in mounts
        )
        or not any(
            m.get("Type") == "bind"
            and m.get("Source") == str(root)
            and m.get("Destination") == "/project"
            and m.get("RW") is True
            for m in mounts
        )
    ):
        raise LocalReleaseError("local-release-container-identity-mismatch")
    return state


def _safe_log_fields(line):
    if len(line) > 4096:
        return None
    try:
        row = json.loads(line)
    except ValueError, RecursionError:
        return None
    if not isinstance(row, dict) or row.get("severity") not in (
        "DEBUG",
        "INFO",
        "WARNING",
        "ERROR",
        "CRITICAL",
    ):
        return None
    fields = {
        key: value
        for key in _LOG_FIELDS
        if isinstance(value := row.get(key), str)
        and re.fullmatch("[A-Za-z][A-Za-z0-9_.-]{0,47}", value)
    }

    if isinstance(
        timestamp := row.get("timestamp"), str
    ) and _TIMESTAMP.fullmatch(timestamp):
        fields["timestamp"] = timestamp
    elapsed = row.get("elapsed_ms")
    if type(elapsed) in (int, float) and 0 <= elapsed < 10**12:
        fields["elapsed_ms"] = round(elapsed, 3)
    return fields


def _safe_health_probes(checks):
    probes = []
    for check in checks[-5:] if isinstance(checks, list) else ():
        if not isinstance(check, dict):
            continue
        start, end, code = (
            check.get(key) for key in ("Start", "End", "ExitCode")
        )
        if (
            not isinstance(start, str)
            or not _TIMESTAMP.fullmatch(start)
            or not isinstance(end, str)
            or not _TIMESTAMP.fullmatch(end)
            or type(code) is not int
            or not -1 <= code <= 255
        ):
            continue
        probe = {"Start": start, "End": end, "ExitCode": code}
        output = check.get("Output")
        if isinstance(output, str):
            retained = []
            size = 0
            bounded = re.sub(rf"^({_PROBE_TIMEOUT}): ", r"\1\n", output[:4096])
            for line in bounded.splitlines(keepends=True):
                marker = line.rstrip("\r\n")
                if marker not in _SAFE_PROBE_LINES and not re.fullmatch(
                    _PROBE_TIMEOUT, marker
                ):
                    continue
                size += len(line)
                if size > 320:
                    break
                retained.append(line)
            probe["Output"] = "".join(retained)
            if probe["Output"] != output:
                probe["output_omitted"] = True
        probes.append(probe)
    return probes


def _diagnostic_state(docker, container, labels):
    row = json.loads(
        docker(
            "container",
            "inspect",
            "--format",
            _DIAGNOSTIC_STATE,
            container,
            timeout=runtime_timeout("request"),
        )
    )
    if row["id"] != container or any(
        row["labels"].get(key) != value for key, value in labels.items()
    ):
        return None
    state = {
        key: row[key]
        for key in ("running", "oom_killed")
        if type(row.get(key)) is bool
    }
    state.update(
        {
            key: row[key]
            for key in ("exit_code", "memory_limit_bytes", "nano_cpus")
            if type(row.get(key)) is int and 0 <= row[key] < 2**64
        }
    )
    if row.get("health") in ("starting", "healthy", "unhealthy"):
        state["health"] = row["health"]
    if row.get("status") in (
        "created",
        "running",
        "paused",
        "restarting",
        "removing",
        "exited",
        "dead",
    ):
        state["status"] = row["status"]
    return state, _safe_health_probes(row.get("health_probes"))


def _note_failed_start(failure, docker, container, labels, port):
    details = {"loopback_port": port}
    if isinstance(failure, LocalReleaseError) and re.fullmatch(
        r"[a-z][a-z0-9-]{0,79}", str(failure)
    ):
        details["failure"] = str(failure)
    if container is not None:
        details["container_id"] = container
        try:
            snapshot = _diagnostic_state(docker, container, labels)
            if snapshot is not None:
                details["state"], probes = snapshot
                if probes:
                    details["health_probes"] = probes
                logs = docker(
                    "logs",
                    "--tail",
                    "20",
                    container,
                    timeout=runtime_timeout("request"),
                    include_stderr=True,
                )
                details["recent_events"] = [
                    event
                    for line in logs.splitlines()[-20:]
                    if (event := _safe_log_fields(line))
                ][-10:]
            else:
                details["diagnostics"] = "container ownership unverified"
        except (
            LocalReleaseError,
            AttributeError,
            KeyError,
            TypeError,
            ValueError,
            RecursionError,
        ):
            details["diagnostics"] = "Docker inspection or logs unavailable"
    prefix = "Local Release startup diagnostics: "
    while True:
        note = prefix + json.dumps(
            details, sort_keys=True, separators=(",", ":")
        )
        if len(note) <= 4096:
            break
        details["recent_events"].pop(0)
    failure.add_note(note)
    return details if "state" in details else None


def _run_label(run_id):
    return sha256(run_id.encode()).hexdigest()
