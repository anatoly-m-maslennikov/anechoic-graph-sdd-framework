"""Build and inspect the release canary container."""

from hashlib import sha256
import json
import os
import re
from pathlib import Path
import subprocess
import sys

from ._release_canary_support import CanaryError
from .release_image__shared import IMAGE_DEADLINES, image_deadline_mode


def _container_command(
    project: Path, cidfile: Path, image: str, selection: dict
):
    instance_id = sha256(
        f"{project.resolve(strict=True)}\0{selection['control_root']}".encode(
            "utf-8"
        )
    ).hexdigest()
    command = [
        "docker",
        "run",
        "-d",
        "--pull=never",
        "--cidfile",
        str(cidfile),
    ]
    command += ["--init", "--read-only", "--cap-drop", "ALL"]
    command += ["--security-opt", "no-new-privileges:true"]
    command += ["--tmpfs", "/tmp:size=128m,mode=1777", "--pids-limit", "128"]
    command += ["--memory", "1536m", "--cpus", "1", "-p", "127.0.0.1::8092"]
    command += ["--mount", f"type=bind,src={project},dst=/project"]
    command += ["--mount", "type=volume,dst=/var/lib/anechoic"]
    command += ["-e", "ANECHOIC_FRAMEWORK_DB_ROOT=/var/lib/anechoic"]
    command += ["-e", "ANECHOIC_RUNTIME_NAMESPACE=docker"]
    command += ["-e", "ANECHOIC_RUNTIME_PROFILE=container-prod"]
    command += ["-e", "ANECHOIC_STARTUP_TIMING=1"]
    command += ["-e", "ANECHOIC_MCP_HTTP_HEALTHCHECK=1"]
    command += ["-e", f"{IMAGE_DEADLINES}={image_deadline_mode(os.environ)}"]
    command += ["-e", f"ANECHOIC_CONTROL_ROOT={selection['control_root']}"]
    command += ["-e", f"ANECHOIC_PROJECT_INSTANCE_ID={instance_id}"]
    command += [
        "-e",
        f"ANECHOIC_HOST_PROJECT_ROOT={project}",
        image,
        "mcp-http",
    ]
    return command


def _inspect_canary(
    root: Path, container: str, timeout: float | None
) -> tuple[bool, str]:
    output = subprocess.run(
        [
            "docker",
            "container",
            "inspect",
            "--format",
            "{{json .State}}",
            container,
        ],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        timeout=timeout,
    ).stdout.strip()
    state = json.loads(output)
    health = state.get("Health") or {}
    checks = health.get("Log") or []
    if checks and checks[-1].get("ExitCode") != 0:
        check = checks[-1]
        output = check.get("Output", "")
        if (
            health.get("Status") == "unhealthy"
            and "ANECHOIC_HEALTH_MCP_PROBE" in output
        ):
            raise CanaryError(
                "local-release-canary-docker-health-failed: MCP initialization or ping failed"
            )
        for line in output.splitlines():
            if line.startswith("RuntimeError: ANECHOIC_HEALTH_BLOCKED: "):
                raise CanaryError(
                    "local-release-canary-docker-health-failed: "
                    + line.partition("ANECHOIC_HEALTH_BLOCKED: ")[2]
                )
            if line.startswith(("ImportError:", "ModuleNotFoundError:")):
                raise CanaryError(
                    f"local-release-canary-docker-health-failed: {line}"
                )
        if check.get("ExitCode") in (126, 127):
            raise CanaryError(
                "local-release-canary-docker-health-failed: probe executable unavailable"
            )
    return state.get("Running") is True, health.get("Status", "")


def _initialize_project(root: Path, project: Path, timeout: float | None):
    subprocess.run(
        ["git", "init", "--quiet", str(project)],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def _published_port(root: Path, container: str, timeout: float | None) -> int:
    publisher = subprocess.run(
        ["docker", "port", container, "8092/tcp"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        timeout=timeout,
    ).stdout.strip()
    binding = re.fullmatch(r"127\.0\.0\.1:([1-9][0-9]{0,4})", publisher)
    if binding is None or int(binding[1]) > 65535:
        raise CanaryError("local-release-canary-port-invalid")
    return int(binding[1])


def _verify_packaged_openapi(root, container, image, timeout):
    observed = subprocess.check_output(
        [
            "docker",
            "container",
            "inspect",
            "--format",
            "{{.Image}}",
            container,
        ],
        cwd=root,
        timeout=timeout,
        text=True,
    ).strip()
    if observed != image:
        raise CanaryError("local-release-canary-openapi-image-mismatch")
    try:
        packaged = subprocess.check_output(
            [
                "docker",
                "exec",
                container,
                "/opt/venv/bin/python",
                "-B",
                "-c",
                "import sys; sys.stdout.buffer.write(open("
                "'/usr/local/share/anechoic/openapi.json', 'rb').read(1048577))",
            ],
            cwd=root,
            timeout=timeout,
            stderr=subprocess.PIPE,
        )
    except subprocess.CalledProcessError as error:
        raise CanaryError("local-release-canary-openapi-unreadable") from error
    _verify_openapi_document(packaged, image, timeout)


def _verify_openapi_document(packaged, image, timeout):
    if len(packaged) > 1048576:
        raise CanaryError("local-release-canary-openapi-too-large")
    try:
        document = json.loads(packaged)
        if not _tool_openapi_contract(document):
            raise ValueError("Unexpected Tool API contract")
        _validate_openapi(document)
    except (ValueError, TypeError, KeyError) as error:
        raise CanaryError("local-release-canary-openapi-invalid") from error

    engine = Path(__file__).resolve().parents[3]
    expected = subprocess.check_output(
        [
            sys.executable,
            "-B",
            "-P",
            "-m",
            "FEATURE_PROGRAMMATIC.API_BACKEND_C116.openapi",
            "--registry",
            "FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/"
            "FEATURE_IWE_CONSOLE_BACKEND/tool_registry.json",
            "--version-file",
            str(engine.parent / "version.toml"),
        ],
        cwd=engine,
        env=os.environ | {"PYTHONPATH": str(engine)},
        timeout=timeout,
    )
    if packaged != expected:
        raise CanaryError("local-release-canary-openapi-stale")
    print(
        f"ANECHOIC_CANARY_OPENAPI {image} {sha256(packaged).hexdigest()}",
        flush=True,
    )


def _tool_openapi_contract(document):
    return (
        document["openapi"] == "3.1.0"
        and set(document["paths"]) == {"/"}
        and set(document["paths"]["/"]) == {"get", "post"}
        and document["paths"]["/"]["get"]["operationId"] == "listTools"
        and document["paths"]["/"]["post"]["operationId"] == "invokeTool"
    )


def _validate_openapi(document):
    try:
        from openapi_spec_validator import validate
        from openapi_spec_validator.validation.exceptions import (
            OpenAPIValidationError,
        )
    except ModuleNotFoundError as error:
        if error.name != "openapi_spec_validator":
            raise
        return
    try:
        validate(document)
    except OpenAPIValidationError as error:
        raise ValueError("Invalid OpenAPI document") from error
