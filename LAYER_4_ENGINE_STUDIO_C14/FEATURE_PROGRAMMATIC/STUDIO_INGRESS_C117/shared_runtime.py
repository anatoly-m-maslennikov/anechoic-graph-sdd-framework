"""Supervise the shared Workbench, API and MCP processes behind ingress."""

import argparse
import asyncio
import json
from contextlib import contextmanager, suppress
from pathlib import Path
import sys
import os
import signal
from tempfile import TemporaryDirectory

import uvicorn

from FEATURE_PROGRAMMATIC.STUDIO_INGRESS_C117.ingress import create_app
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    http_log_config,
    http_log_level,
)
from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout


async def _start(module, socket, *arguments):
    child = await asyncio.create_subprocess_exec(
        sys.executable,
        "-B",
        "-P",
        "-m",
        module,
        "--socket",
        str(socket),
        *map(str, arguments),
        stdin=asyncio.subprocess.PIPE,
        stdout=sys.stderr,
    )
    try:
        async with asyncio.timeout(runtime_timeout("work")):
            while not socket.exists():
                if child.returncode is not None:
                    raise RuntimeError(f"{module} exited before readiness")
                await asyncio.sleep(0.05)
        return child
    except BaseException:
        await _stop(child)
        raise


async def _stop(child, *, parent_pipe=False):
    if child.returncode is not None:
        return
    if child.stdin is not None:
        child.stdin.close()
    if not parent_pipe:
        with suppress(ProcessLookupError):
            child.terminate()
    try:
        await asyncio.wait_for(child.wait(), runtime_timeout("drain"))
    except TimeoutError:
        with suppress(ProcessLookupError):
            child.terminate()
        try:
            await asyncio.wait_for(child.wait(), runtime_timeout("shutdown"))
        except TimeoutError:
            with suppress(ProcessLookupError):
                child.kill()
            await child.wait()


_WORKBENCH = (
    "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
    "FEATURE_IWE_CONSOLE_BACKEND.shared_backend_process"
)
_API = "FEATURE_PROGRAMMATIC.API_BACKEND_C116.shared_api"
_MCP = "FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP"


async def serve(settings, *, host="0.0.0.0", port=8092):
    arguments = () if settings is None else ("--host-settings", settings)
    await _serve(arguments, host=host, port=port)


async def serve_project(args, *, http, host="0.0.0.0", port=8092):
    arguments = ["--project-root", args.project_root]
    for flag, value in (
        ("--control-root", args.control_root),
        ("--instance-id", args.instance_id),
        ("--host-project-root", args.host_project_root),
    ):
        if value is not None:
            arguments += [flag, value]
    os.environ.setdefault("ANECHOIC_RUNTIME_PROFILE", "host-test")
    await _serve(arguments, pinned=True, http=http, host=host, port=port)


async def _stdio(api):
    return await asyncio.create_subprocess_exec(
        sys.executable,
        "-B",
        "-P",
        "-m",
        _MCP + ".server",
        "--backend-socket",
        str(api),
    )


class IngressServer(uvicorn.Server):
    @contextmanager
    def capture_signals(self):
        """Leave signals to the supervisor so it can reap the peers."""
        yield


async def _serve(
    workbench_args, *, pinned=False, http=True, host="0.0.0.0", port=8092
):
    loop = asyncio.get_running_loop()
    owner = asyncio.current_task()
    terminating = False

    def stop():
        nonlocal terminating
        if not terminating:
            terminating = True
            owner.cancel()

    loop.add_signal_handler(signal.SIGTERM, stop)
    try:
        await _run(workbench_args, pinned, http, host, port)
    except asyncio.CancelledError:
        if not terminating:
            raise
    finally:
        loop.remove_signal_handler(signal.SIGTERM)


async def _run(workbench_args, pinned, http, host, port):
    children = []
    server = None
    serving = None
    watches = []
    with TemporaryDirectory(
        prefix="anechoic-ingress-", dir="/tmp"
    ) as directory:
        root = Path(directory).resolve()
        workbench, api, mcp = (
            root / name for name in ("workbench.sock", "api.sock", "mcp.sock")
        )
        try:
            children.append(
                await _start(_WORKBENCH, workbench, *workbench_args)
            )
            api_args = ["--pinned"] if pinned else []
            children.append(
                await _start(
                    _API, api, "--workbench-socket", workbench, *api_args
                )
            )
            if http:
                module = ".http_server" if pinned else ".shared_http_server"
                children.append(
                    await _start(
                        _MCP + ".gateway" + module,
                        mcp,
                        "--backend-socket",
                        api,
                    )
                )
                server = IngressServer(
                    uvicorn.Config(
                        create_app(str(mcp), str(api)),
                        host=host,
                        port=port,
                        access_log=False,
                        log_config=http_log_config("STUDIO_INGRESS"),
                        log_level=http_log_level(),
                        timeout_graceful_shutdown=runtime_timeout("drain"),
                    )
                )
                serving = asyncio.create_task(server.serve())
            else:
                frontend = await _stdio(api)
                children.append(frontend)
                serving = asyncio.create_task(frontend.wait())
            watches = [
                asyncio.create_task(child.wait()) for child in children[:2]
            ]
            if http:
                watches.append(asyncio.create_task(children[2].wait()))
            done, _ = await asyncio.wait(
                [serving, *watches], return_when=asyncio.FIRST_COMPLETED
            )
            if serving not in done:
                raise RuntimeError("A Studio process exited")
            if await serving not in (None, 0):
                raise RuntimeError("MCP stdio exited with an error")
        finally:
            if (
                server is not None
                and serving is not None
                and not serving.done()
            ):
                server.should_exit = True
                await asyncio.shield(serving)
            for index in range(len(children) - 1, -1, -1):
                await _stop(children[index], parent_pipe=index == 0)
            for task in watches:
                task.cancel()
            if watches:
                await asyncio.gather(*watches, return_exceptions=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--host-settings")
    mode.add_argument("--project-root")
    parser.add_argument("--control-root")
    parser.add_argument("--instance-id")
    parser.add_argument("--host-project-root")
    parser.add_argument(
        "--transport",
        choices=("stdio", "streamable-http"),
        default="streamable-http",
    )
    parser.add_argument(
        "--host", choices=("0.0.0.0", "127.0.0.1"), default="0.0.0.0"
    )
    parser.add_argument("--port", type=int, default=8092)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    try:
        if args.project_root is None:
            asyncio.run(
                serve(args.host_settings, host=args.host, port=args.port)
            )
        else:
            asyncio.run(
                serve_project(
                    args,
                    http=args.transport == "streamable-http",
                    host=args.host,
                    port=args.port,
                )
            )
    except OSError, RuntimeError, TimeoutError, ValueError:
        print(
            json.dumps(
                {
                    "component": "C117",
                    "event": "studio_startup_failed",
                    "severity": "ERROR",
                }
            ),
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
