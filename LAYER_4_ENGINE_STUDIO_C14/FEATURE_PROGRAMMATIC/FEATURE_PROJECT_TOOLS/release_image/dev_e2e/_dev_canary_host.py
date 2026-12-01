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
_ATOM_CRATE = "FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30/atom_ingest"
_GRAPH_CRATE = (
    "FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/"
    "FEATURE_IMPORT_GRAPH_C61/source_capture_rust"
)


def _build_loader(engine, crate, environment, *options):
    target = engine.parent / ".anechoic_tmp/workbench/atom-loader"
    try:
        subprocess.run(
            (
                "cargo",
                "build",
                "--locked",
                "--release",
                *options,
                "--target-dir",
                str(target),
            ),
            cwd=engine / crate,
            env=environment,
            check=True,
        )
    except FileNotFoundError as error:
        raise RuntimeError(
            "Install Rustup and put Cargo on PATH for Dev E2E."
        ) from error
    return target


def _configure_loaders(engine, environment):
    capture = environment.get("ANECHOIC_ATOM_INGEST")
    if not capture or (
        capture == "python" and not environment.get("ANECHOIC_ATOM_WATCHER")
    ):
        target = _build_loader(
            engine,
            _ATOM_CRATE,
            environment,
            "--no-default-features",
            "--features",
            "event-source",
        )
        key = (
            "ANECHOIC_ATOM_WATCHER"
            if capture == "python"
            else "ANECHOIC_ATOM_INGEST"
        )
        environment[key] = str(target / "release/anechoic-atom-ingest")
    if not environment.get("ANECHOIC_C61_CAPTURE_BIN"):
        build_env = environment | {"DUCKDB_DOWNLOAD_LIB": "1"}
        build_env.pop("DUCKDB_LIB_DIR", None)
        target = _build_loader(engine, _GRAPH_CRATE, build_env)
        darwin = sys.platform == "darwin"
        library_name = "libduckdb.dylib" if darwin else "libduckdb.so"
        libraries = list(
            target.glob(f"duckdb-download/*/v2.0.0/{library_name}")
        )
        if len(libraries) != 1:
            raise RuntimeError(
                "The locked Graph Loader DuckDB library is unavailable"
            )
        library_env = "DYLD_LIBRARY_PATH" if darwin else "LD_LIBRARY_PATH"
        environment[library_env] = str(libraries[0].parent)
        environment["ANECHOIC_C61_CAPTURE_BIN"] = str(
            target / "release/anechoic-graph-source-capture"
        )
    environment["ANECHOIC_STARTUP_TIMING"] = "1"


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
    _configure_loaders(engine, environment)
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
