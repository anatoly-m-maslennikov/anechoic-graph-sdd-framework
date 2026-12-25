"""Own C206 and C207 in one container only after C201 settles the Project."""

import os
import secrets
import socket
import subprocess
import sys
from contextlib import ExitStack, contextmanager
from dataclasses import field
from uuid import uuid4

import httpx
from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

from .project_readiness_http import readiness_bridge


@dataclass(
    frozen=True,
    config=ConfigDict(
        strict=True,
        extra="forbid",
        arbitrary_types_allowed=True,
        hide_input_in_errors=True,
    ),
)
class Child:
    process: subprocess.Popen
    port: int
    launch_id: str
    token: str = field(repr=False)


def _stop(process):
    if process.poll() is None:
        process.terminate()
    process.wait()


def _launch(owned, service, host, port, level, extra):
    launch_id, token = uuid4().hex, secrets.token_urlsafe(32)
    with socket.socket() as listener:
        listener.bind((host, port))
        listener.listen()
        address = listener.getsockname()[1]
        env = {
            **os.environ,
            **extra,
            "ANECHOIC_LOG_LEVEL": level,
            "ANECHOIC_SERVICE_LAUNCH": launch_id,
            "ANECHOIC_SERVICE_HEALTH_TOKEN": token,
        }
        fd = listener.fileno()
        argv = [
            sys.executable,
            "-B",
            "-m",
            f"{__package__}.service_process",
            service,
            str(fd),
        ]
        process = subprocess.Popen(argv, pass_fds=(fd,), env=env)
    owned.callback(_stop, process)
    return Child(process, address, launch_id, token)


def _await_health(service, child):
    """Wait for one correlated reply on the inherited listening socket."""
    error = f"{service} did not confirm health for its owned launch"
    if child.process.poll() is not None:
        raise RuntimeError(error)
    expected = {"ready": True, "launch_id": child.launch_id}
    headers = {"Authorization": f"Bearer {child.token}"}
    with httpx.Client(trust_env=False, timeout=None) as client:
        try:
            reply = client.get(
                f"http://127.0.0.1:{child.port}/health", headers=headers
            )
            ready = reply.status_code == 200 and reply.json() == expected
        except (httpx.RequestError, ValueError) as failure:
            raise RuntimeError(error) from failure
    if not ready or child.process.poll() is not None:
        raise RuntimeError(error)


@contextmanager
def start_services(
    owner,
    *,
    mcp_host="127.0.0.1",
    mcp_port=0,
    log_level="INFO",
    project_bindings=(),
    tools=None,
):
    """Launch one Backend and then one MCP. Do not retry a refused child."""
    if owner.readiness is None:
        raise ValueError(
            "Service startup requires a confirmed Project publication"
        )
    with ExitStack() as owned:
        routing = {
            "ANECHOIC_READINESS_PORT": "",
            "ANECHOIC_LIFECYCLE_TOOLS": "1" if tools else "0",
        }
        if tools and not project_bindings:
            raise ValueError("Tools require explicit Project bindings")
        if project_bindings:
            if not any(project is owner for project, _ in project_bindings):
                raise ValueError(
                    "Primary owner is not in the shared Project bindings"
                )
            port = owned.enter_context(
                readiness_bridge(project_bindings, tools=tools)
            )
            routing["ANECHOIC_READINESS_PORT"] = str(port)
        backend = _launch(owned, "backend", "127.0.0.1", 0, log_level, routing)
        _await_health("Backend", backend)
        mcp = _launch(
            owned,
            "mcp",
            mcp_host,
            mcp_port,
            log_level,
            {
                **routing,
                "ANECHOIC_BACKEND_PORT": str(backend.port),
                "ANECHOIC_BACKEND_LAUNCH": backend.launch_id,
                "ANECHOIC_BACKEND_HEALTH_TOKEN": backend.token,
            },
        )
        _await_health("MCP", mcp)
        yield backend, mcp
