"""Serve disposable Projects for the host Dev E2E scenarios."""

from contextlib import contextmanager
import json
import os
import signal
import socket
import subprocess
import sys
from time import monotonic, sleep
from urllib.request import ProxyHandler, build_opener

from runtime_settings_CS7.runtime_settings_CS7__public import DEFAULT_TIMEOUTS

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


def _wait_for_http(process, endpoint, log, deadline):
    while process.poll() is None and (
        deadline is None or monotonic() < deadline
    ):
        try:
            with _HTTP.open(
                endpoint + "/anechoic/health",
                timeout=None
                if deadline is None
                else DEFAULT_TIMEOUTS.probe_seconds,
            ) as response:
                state = json.load(response)["state"]
        except OSError, ValueError, KeyError:
            state = None
        if state == "ready":
            return
        if state == "degraded":
            break
        sleep(0.25)
    raise RuntimeError(f"Dev E2E host runtime failed. Log: {log}")


def _shared_command(projects, artifacts, port):
    settings = artifacts / "shared-host.toml"
    settings.write_text(
        f"schema_version=1\n[shared_mcp]\nprojects_root={json.dumps(str(projects))}\n"
        f"http_port={port}\nmax_loaded_projects=2\n"
        '[project_defaults]\nworkbench_storage="memory"\njournal_storage="files"\n'
    )
    return [
        "FEATURE_PROGRAMMATIC.STUDIO_INGRESS_C117.shared_runtime",
        "--host-settings",
        str(settings),
        "--host",
        "127.0.0.1",
    ]


def _stop_host(process, shared):
    if process.poll() is not None:
        return
    process.terminate()
    if shared:
        try:
            process.wait(
                timeout=DEFAULT_TIMEOUTS.drain_seconds
                + DEFAULT_TIMEOUTS.shutdown_seconds
            )
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)


@contextmanager
def host_canary(source, project, artifacts, *, shared=False):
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
    if shared:
        environment["ANECHOIC_ATOM_INGEST"] = "python"
        environment["ANECHOIC_TEST_IMAGE_DEADLINES"] = "1"
        for key in (
            "ANECHOIC_FRAMEWORK_DB_ROOT",
            "ANECHOIC_HOST_SETTINGS",
            "ANECHOIC_PROJECT_ROOT",
        ):
            environment.pop(key, None)
        target = _shared_command(project, artifacts, port)
    else:
        target = [
            "FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.host_http",
            "--project-root",
            str(project),
        ]
    _configure_loaders(engine, environment)
    command = [sys.executable, "-B", "-P", "-m", *target, "--port", str(port)]
    log = artifacts / (
        "shared-host-runtime.log" if shared else "host-runtime.log"
    )
    with (
        log.open("wb") as stream,
        subprocess.Popen(
            command,
            cwd=engine,
            env=environment,
            stdout=stream,
            stderr=stream,
            start_new_session=shared,
        ) as process,
    ):
        endpoint = f"http://127.0.0.1:{port}"
        try:
            _wait_for_http(
                process,
                endpoint,
                log,
                monotonic() + DEFAULT_TIMEOUTS.work_seconds
                if shared
                else None,
            )
            yield endpoint
        finally:
            _stop_host(process, shared)
