"""Build the candidate container invocation and probe its MCP endpoint."""

import asyncio
from contextlib import contextmanager, suppress
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import sys
import time

from ._release_canary_inputs import CanaryError
from .full_suite_docker import (
    IMAGE_DEADLINES,
    image_deadline_mode,
    image_timeout,
)


def _mcp_ready(
    port: int, timeout: float | None, *, query_enabled: bool = True
) -> bool:
    if timeout is not None and timeout <= 0:
        return False

    async def query() -> bool:
        from httpx2 import AsyncClient
        from mcp.client.session import ClientSession
        from mcp.client.streamable_http import streamable_http_client

        async with AsyncClient(
            trust_env=False, follow_redirects=False, timeout=timeout
        ) as client:
            url = f"http://127.0.0.1:{port}/anechoic/mcp"
            async with streamable_http_client(
                url, http_client=client
            ) as streams:
                async with ClientSession(*streams) as session:
                    await session.initialize()
                    if not query_enabled:
                        await session.send_ping()
                        return True
                    result = await session.call_tool(
                        "query_run",
                        {
                            "sql": "SELECT 1 AS ready FROM framework.atoms "
                            "LIMIT 1",
                            "result_delivery": "inline",
                            "result_format": "json_matrix",
                        },
                    )
                    data = result.structured_content
                    return (
                        not result.is_error
                        and isinstance(data, dict)
                        and data.get("rows") == [[1]]
                    )

    try:
        return asyncio.run(asyncio.wait_for(query(), timeout))
    except Exception:
        return False


@contextmanager
def _candidate_tag(root: Path, attempt: Path, image: str, run_id: str):
    if (
        not isinstance(run_id, str)
        or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", run_id) is None
    ):
        raise CanaryError("local-release-canary-run-id-invalid")
    token = sha256(str(attempt).encode()).hexdigest()[:16]
    tag = f"anechoic-runtime:candidate-{run_id[:96]}-{token}"
    try:
        subprocess.run(
            ["docker", "image", "tag", image, tag],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
            timeout=image_timeout(30),
        )
    except (OSError, subprocess.SubprocessError) as error:
        raise CanaryError("local-release-canary-image-tag-failed") from error
    try:
        yield
    finally:
        failure = sys.exception()
        try:
            subprocess.run(
                ["docker", "image", "rm", tag],
                cwd=root,
                check=True,
                capture_output=True,
                text=True,
                timeout=image_timeout(30),
            )
        except (OSError, subprocess.SubprocessError) as error:
            if failure is None:
                raise CanaryError(
                    "local-release-canary-image-untag-failed"
                ) from error
            failure.add_note(f"Candidate tag {tag} cleanup failed.")


def _canary_command(project, selection, cidfile, image, instance_id):
    return [
        "docker",
        "run",
        "-d",
        "--pull=never",
        "--cidfile",
        str(cidfile),
        "--init",
        "--read-only",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges:true",
        "--tmpfs",
        "/tmp:size=128m,mode=1777",
        "--pids-limit",
        "128",
        "--memory",
        "1536m",
        "--cpus",
        "1",
        "-p",
        "127.0.0.1::8092",
        "--mount",
        f"type=bind,src={project},dst=/project",
        "--mount",
        "type=volume,dst=/var/lib/anechoic",
        "-e",
        "ANECHOIC_FRAMEWORK_DB_ROOT=/var/lib/anechoic",
        "-e",
        "ANECHOIC_RUNTIME_NAMESPACE=docker",
        "-e",
        f"{IMAGE_DEADLINES}={image_deadline_mode(os.environ)}",
        "-e",
        f"ANECHOIC_CONTROL_ROOT={selection['control_root']}",
        "-e",
        f"ANECHOIC_PROJECT_INSTANCE_ID={instance_id}",
        "-e",
        f"ANECHOIC_HOST_PROJECT_ROOT={project}",
        image,
        "mcp-http",
    ]


def _published_canary_port(root, container):
    publisher = subprocess.run(
        ["docker", "port", container, "8092/tcp"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        timeout=image_timeout(30),
    ).stdout.strip()
    binding = re.fullmatch(r"127\.0\.0\.1:([1-9][0-9]{0,4})", publisher)
    if binding is None or int(binding[1]) > 65535:
        raise CanaryError("local-release-canary-port-invalid")
    return int(binding[1])


def _canary_running(root, container, startup_timeout, deadline):
    inspect_timeout = (
        None
        if startup_timeout is None
        else max(0.01, min(30, deadline - time.monotonic()))
    )
    running = subprocess.run(
        [
            "docker",
            "container",
            "inspect",
            "--format",
            "{{.State.Running}}",
            container,
        ],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        timeout=inspect_timeout,
    ).stdout.strip()
    return running


def _report_canary_logs(root: Path, container: str) -> None:
    with suppress(OSError, subprocess.SubprocessError, ValueError):
        logs = subprocess.run(
            ["docker", "logs", "--tail", "60", container],
            cwd=root,
            check=True,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
        )
        tail = "\n".join(
            part.rstrip() for part in (logs.stdout, logs.stderr) if part
        )[-8000:].strip()
        if tail:
            print(
                f"Canary container log tail:\n{tail}",
                file=sys.stderr,
                flush=True,
            )
