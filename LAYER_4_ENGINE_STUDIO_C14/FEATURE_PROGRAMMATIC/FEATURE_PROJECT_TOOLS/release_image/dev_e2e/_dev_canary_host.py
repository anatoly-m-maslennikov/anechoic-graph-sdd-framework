"""Serve one disposable Project for the host MCP and browser scenarios."""

from contextlib import contextmanager
import json
import os
import socket
import subprocess
import sys
from time import sleep
from urllib.request import ProxyHandler, build_opener

_HTTP = build_opener(ProxyHandler({}))


def _loopback_port():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]


def _wait_for_http(process, endpoint, log):
    while process.poll() is None:
        try:
            with _HTTP.open(endpoint + "/anechoic/health") as response:
                state = json.load(response)["state"]
        except OSError, ValueError, KeyError:
            state = None
        if state == "ready":
            return
        if state == "degraded":
            break
        sleep(0.25)
    raise RuntimeError(f"Dev E2E host runtime failed. Log: {log}")


@contextmanager
def host_canary(source, project, artifacts):
    engine = source / "LAYER_4_ENGINE_STUDIO_C14"
    environment = dict(
        os.environ,
        PYTHONPATH=str(engine),
        ANECHOIC_RUNTIME_PROFILE="host-test",
        ANECHOIC_ARCHIVES="load",
    )
    environment.pop("ANECHOIC_RUNTIME_NAMESPACE", None)
    environment.setdefault("ANECHOIC_TEST_IMAGE_DEADLINES", "0")
    port = _loopback_port()
    command = [
        sys.executable,
        "-B",
        "-P",
        "-m",
        "FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.host_http",
        "--port",
        str(port),
        "--project-root",
        str(project),
    ]
    log = artifacts / "host-runtime.log"
    with (
        log.open("wb") as stream,
        subprocess.Popen(
            command, cwd=engine, env=environment, stdout=stream, stderr=stream
        ) as process,
    ):
        endpoint = f"http://127.0.0.1:{port}"
        try:
            _wait_for_http(process, endpoint, log)
            yield endpoint
        finally:
            if process.poll() is None:
                process.terminate()
