"""Supervise the shared Workbench, API and MCP processes behind ingress."""

import argparse
import asyncio
from contextlib import suppress
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import uvicorn

from FEATURE_PROGRAMMATIC.STUDIO_INGRESS.ingress import create_app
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


async def serve(settings, *, host="0.0.0.0", port=8092):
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
                await _start(
                    "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.shared_backend_process",
                    workbench,
                    "--host-settings",
                    settings,
                )
            )
            children.append(
                await _start(
                    "FEATURE_PROGRAMMATIC.API_BACKEND.shared_api",
                    api,
                    "--workbench-socket",
                    workbench,
                )
            )
            children.append(
                await _start(
                    "FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.shared_http_server",
                    mcp,
                    "--backend-socket",
                    api,
                )
            )
            server = uvicorn.Server(
                uvicorn.Config(
                    create_app(str(mcp), str(api)),
                    host=host,
                    port=port,
                    access_log=False,
                    log_config=http_log_config("STUDIO_INGRESS"),
                    log_level=http_log_level(),
                )
            )
            serving = asyncio.create_task(server.serve())
            watches = [asyncio.create_task(child.wait()) for child in children]
            done, _ = await asyncio.wait(
                [serving, *watches], return_when=asyncio.FIRST_COMPLETED
            )
            if serving not in done:
                server.should_exit = True
                await serving
                raise RuntimeError("A shared Studio process exited")
            await serving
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
    parser.add_argument("--host-settings", required=True)
    args = parser.parse_args()
    asyncio.run(serve(args.host_settings))


if __name__ == "__main__":
    main()
