"Coordinate Tool calls across admitted Projects over a private Unix socket."

from __future__ import annotations

import argparse
import asyncio
import json
from contextlib import asynccontextmanager
from functools import partial
import logging
import os
import threading

from starlette.applications import Starlette
from starlette.responses import JSONResponse, StreamingResponse
from starlette.routing import Route
import uvicorn

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.project__shared import (
    ProjectSelectionError,
)

from ....backend_process import _OwnerServer, _launch_stop, _socket_path
from ....backend_tool_api import tool_failure_result
from ....host_runtime_config import (
    HostRuntimeConfigError,
    OutsideProjectRootError,
    _canonical_directory,
    load_host_runtime_config,
    resolve_host_project,
)
from ....project_admission import select_runtime_project
from ....project_tool_session import ProjectToolSession, ToolProtocolError
from ..shared_project_catalog import SharedToolFrontier, ToolContract
from ....shared_project_catalog import (
    contract_digest,
    discover_frontier,
    native_tools,
)
from ....shared_project_pool import ProjectCapacityError, SharedProjectPool
from ...._shared_project_memory import remember_project
from FEATURE_PROGRAMMATIC.tool_http_contract.tool_http_contract__shared import (
    public_tool,
)


_LOG = logging.getLogger(__name__)
_FIELDS = {"name", "arguments", "session_id", "public_base_url"}


class SharedProjectRefusal(ValueError):
    pass


def _fault(
    code,
    *,
    message=None,
    scope="project",
    project=None,
    tool_result=None,
    status=200,
):
    error = {"code": code, "message": message or code, "scope": scope}
    if scope == "tool":
        error["tool_result"] = (
            tool_result
            if tool_result is not None
            else tool_failure_result(code, message or code)
        )
    return JSONResponse(
        {"error": error, "project": project}, status_code=status
    )


def _envelope(value, *, pinned=False):
    if (
        not isinstance(value, dict)
        or set(value) != _FIELDS
        or not isinstance(value["name"], str)
        or not value["name"]
        or any(
            value[key] is not None
            and (not isinstance(value[key], str) or not value[key].strip())
            for key in ("session_id", "public_base_url")
        )
    ):
        raise SharedProjectRefusal("invalid_tool_request")
    if pinned and value["arguments"] is None:
        value["arguments"] = {}
    if not isinstance(value["arguments"], dict) or (
        not pinned and "project_root" not in value["arguments"]
    ):
        raise SharedProjectRefusal("missing_project_root")
    return value


def _lease_envelope(value, frontier, *, pinned=False):
    envelope = _envelope(value, pinned=pinned)
    if envelope["name"] not in {
        "atom_lifecycle_create_update_atom",
        "atom_lifecycle_change_atom_status",
    }:
        raise SharedProjectRefusal("tool_unavailable")
    if frontier is None:
        raise SharedProjectRefusal("shared_gateway_unavailable")
    return envelope


class _LeasedStreamResponse(StreamingResponse):
    """Release the pool lease even if streaming never starts."""

    def __init__(self, content, release):
        super().__init__(content, media_type="application/x-ndjson")
        self._release = release

    async def __call__(self, scope, receive, send):
        try:
            await super().__call__(scope, receive, send)
        finally:
            release = asyncio.create_task(self._release())
            try:
                await asyncio.shield(release)
            except asyncio.CancelledError:
                await release
                raise


class SharedBackend:
    pinned = False

    def __init__(self, config, gateway_factory=None):
        self.config = config
        factory = gateway_factory or partial(
            ProjectToolSession,
            workbench_storage=config.workbench_storage,
            journal_storage=config.journal_storage,
        )
        self.pool = SharedProjectPool(config.max_loaded_projects, factory)
        self.frontier = None
        self._known_projects = {}

    async def initialize(self):
        self.frontier = await discover_frontier(self.config)

    async def close(self):
        self.frontier = None
        await self.pool.close()

    def status(self):
        frontier = self.frontier
        return {
            "pid": os.getpid(),
            "shared_runtime_id": self.config.shared_runtime_id,
            "initialized": frontier is not None,
            "advertised_tools": sorted(frontier.tools)
            if frontier is not None
            else [],
            "warnings": list(frontier.warnings)
            if frontier is not None
            else [],
            "known_project_contexts": list(self._known_projects.values()),
            **self.pool.status(),
        }

    def _current_config(self):
        try:
            current = load_host_runtime_config(self.config.source_path)
        except HostRuntimeConfigError as error:
            raise SharedProjectRefusal("host_configuration_invalid") from error
        if current != self.config:
            raise SharedProjectRefusal("host_configuration_stale")

    def select(self, value):
        if not isinstance(value, str):
            raise SharedProjectRefusal("invalid_project_root")
        try:
            return resolve_host_project(self.config, value)
        except OutsideProjectRootError as error:
            raise SharedProjectRefusal("outside_project_root") from error
        except (
            HostRuntimeConfigError,
            ProjectSelectionError,
        ) as error:
            raise SharedProjectRefusal("invalid_project_root") from error

    async def select_project(self, request):
        try:
            value = await request.json()
            if not isinstance(value, dict) or set(value) != {"project_root"}:
                raise SharedProjectRefusal("invalid_project_root")
            self._current_config()
            binding = await asyncio.to_thread(
                self.select, value["project_root"]
            )
            return JSONResponse(
                {
                    "result": {
                        "project_name": binding.project_name,
                        "project_prefix": binding.project_prefix,
                        "instance_id": binding.instance_id,
                    }
                }
            )
        except SharedProjectRefusal as error:
            return _fault(str(error))
        except OSError, RuntimeError, TypeError, ValueError:
            return _fault("invalid_project_root")

    def _cached_root(self, value):
        if not isinstance(value, str):
            raise SharedProjectRefusal("invalid_project_root")
        try:
            root = _canonical_directory(value)
        except HostRuntimeConfigError as error:
            raise SharedProjectRefusal("invalid_project_root") from error
        if (
            root != self.config.projects_root
            if self.config.single_project
            else root == self.config.projects_root
            or not root.is_relative_to(self.config.projects_root)
        ):
            raise SharedProjectRefusal("outside_project_root")
        return root

    async def _lease(self, value, name):
        self._current_config()
        if name.startswith("atom_lifecycle_"):
            cached = await self.pool.acquire_cached(self._cached_root(value))
            if cached is not None:
                return cached, cached.selection
        selected = await asyncio.to_thread(self.select, value)
        return await self.pool.acquire(selected), selected

    async def _selected_tool(self, entry):
        gateway = entry.gateway
        async with entry.adoption_lock:
            old = entry.selection
            try:
                selector = partial(
                    select_runtime_project,
                    control_root=old.control_relative.as_posix(),
                    instance_id=old.instance_id,
                    host_root=str(old.host_root)
                    if old.host_root is not None
                    else None,
                )
                if self.pinned:
                    selected = await asyncio.to_thread(selector, str(old.root))
                else:
                    selected = await asyncio.to_thread(
                        resolve_host_project,
                        self.config,
                        str(old.root),
                        selector=selector,
                    )
            except (
                OSError,
                ProjectSelectionError,
                HostRuntimeConfigError,
            ) as error:
                raise SharedProjectRefusal(
                    "project_declarations_stale"
                ) from error
            continuity = (
                "root",
                "control_root",
                "control_relative",
                "instance_id",
                "host_root",
                "project_name",
                "project_prefix",
                "manifest_path",
            )
            if (
                any(
                    getattr(selected, key) != getattr(old, key)
                    for key in continuity
                )
                or selected.manifest_ref.partition("@")[0]
                != old.manifest_ref.partition("@")[0]
            ):
                raise SharedProjectRefusal("project_declarations_stale")
            launch, catalog, digest = await gateway.selected_candidate(
                selected
            )

            def install():
                gateway.adopt_selected(selected, launch, catalog, digest)
                if self.pinned:
                    self.selection = selected

            await self.pool.adopt_selected(entry, selected, install)
            return selected, launch

    async def _current_tool(self, entry, selection, name):
        launch = None
        try:
            if isinstance(
                getattr(entry.gateway, "selected_launch_id", None), str
            ):
                selection, launch = await self._selected_tool(entry)
            else:
                if entry.selection != selection:
                    raise SharedProjectRefusal("project_declarations_stale")
                await entry.gateway.ensure_current()
        except ToolProtocolError as error:
            if error.code == "tool_registry_stale":
                raise SharedProjectRefusal(error.code) from error
            raise
        advertised = self.frontier.tools.get(name)
        if advertised is None:
            raise SharedProjectRefusal("tool_unavailable")
        native = next(
            (
                tool
                for tool in native_tools(entry.gateway)
                if tool["name"] == name
            ),
            None,
        )
        if native is None or contract_digest(native) != advertised.digest:
            raise SharedProjectRefusal("project_tool_frontier_stale")
        return selection, launch

    def _remember(self, selection):
        return remember_project(self._known_projects, selection)

    async def _call_tool(self, entry, envelope, source, *, launch=None):
        native = {
            key: value
            for key, value in envelope["arguments"].items()
            if key != "project_root"
        }
        return await entry.gateway.call_tool(
            envelope["name"],
            native,
            session_id=envelope["session_id"],
            public_base_url=envelope["public_base_url"],
            asserted_project_root=source,
            **({"expected_launch": launch} if launch is not None else {}),
        )

    def _source(self, arguments):
        return arguments["project_root"]

    async def dispatch(
        self, envelope, *, expected_instance=None, stream=False
    ):
        entry = project = None
        handed_off = False
        try:
            if self.frontier is None:
                raise SharedProjectRefusal("shared_gateway_unavailable")
            name, arguments = envelope["name"], envelope["arguments"]
            source = self._source(arguments)
            entry, selected = await self._lease(source, name)
            if not name.startswith("atom_lifecycle_") and not isinstance(
                getattr(entry.gateway, "selected_launch_id", None), str
            ):
                selected = await asyncio.to_thread(
                    self.select, str(selected.root)
                )
            if expected_instance is not None and (
                expected_instance != selected.instance_id
            ):
                raise SharedProjectRefusal("project_declarations_stale")
            self._current_config()
            selected, launch = await self._current_tool(entry, selected, name)
            project = self._remember(selected)
            if stream:
                response = self._stream_response(
                    entry, envelope, source, launch, project
                )
                handed_off = True
                return response
            result = await self._call_tool(
                entry,
                envelope,
                source,
                **({"launch": launch} if launch is not None else {}),
            )
            return JSONResponse({"result": result, "project": project})
        except SharedProjectRefusal as error:
            return _fault(str(error), project=project)
        except ProjectCapacityError:
            return _fault("project_gateway_busy", project=project)
        except ToolProtocolError as error:
            return _fault(
                error.code,
                message=str(error),
                scope="tool",
                project=project,
                tool_result=error.tool_result,
                status=error.status_code if self.pinned else 200,
            )
        except (OSError, RuntimeError, TypeError, ValueError) as error:
            _LOG.warning(
                "Shared Backend request failed: %s", type(error).__name__
            )
            return _fault("shared_gateway_failure", project=project)
        finally:
            if entry is not None and not handed_off:
                await self.pool.release(entry)

    def _stream_response(self, entry, envelope, source, launch, project):
        name, arguments = envelope["name"], envelope["arguments"]
        if name != "query_run":
            raise SharedProjectRefusal("invalid_tool_request")
        native = {
            key: value
            for key, value in arguments.items()
            if key != "project_root"
        }

        async def frames():
            try:
                async with entry.gateway.astream_tool(
                    name,
                    native,
                    session_id=envelope["session_id"],
                    public_base_url=envelope["public_base_url"],
                    asserted_project_root=source,
                    **(
                        {"expected_launch": launch}
                        if launch is not None
                        else {}
                    ),
                ) as response:
                    yield (
                        json.dumps(
                            {"type": "project", "project": project},
                            separators=(",", ":"),
                        )
                        + "\n"
                    ).encode()
                    async for chunk in response.aiter_bytes():
                        yield chunk
                        await asyncio.sleep(0)
            except OSError, RuntimeError, TypeError, ValueError:
                yield b'{"type":"error","code":"workbench_unavailable","message":"Query stream failed"}\n'

        return _LeasedStreamResponse(
            frames(), lambda: self.pool.release(entry)
        )

    @staticmethod
    def _validate_lease_instance(request, selected):
        expected = request.headers.get("X-Anechoic-Project-Instance")
        if expected is not None and expected != selected.instance_id:
            raise SharedProjectRefusal("project_declarations_stale")

    async def lease_tool_context(self, request):
        entry = None
        try:
            envelope = _lease_envelope(
                await request.json(), self.frontier, pinned=self.pinned
            )
            name, arguments = envelope["name"], envelope["arguments"]
            entry, selected = await self._lease(self._source(arguments), name)
            self._validate_lease_instance(request, selected)
            self._current_config()
            selected, launch = await self._current_tool(entry, selected, name)
            if launch is not None:
                raise SharedProjectRefusal("workbench_unavailable")
            context = await entry.gateway.tool_context()
            project = self._remember(selected)

            async def hold():
                try:
                    yield (
                        json.dumps(
                            {"result": context, "project": project}
                        ).encode()
                        + b"\n"
                    )
                    await asyncio.Event().wait()
                finally:
                    await asyncio.shield(self.pool.release(entry))

            return StreamingResponse(hold(), media_type="application/x-ndjson")
        except SharedProjectRefusal as error:
            result = _fault(str(error))
        except ProjectCapacityError:
            result = _fault("project_gateway_busy")
        except ToolProtocolError as error:
            result = _fault(
                error.code,
                message=str(error),
                scope="tool",
                tool_result=error.tool_result,
                status=error.status_code if self.pinned else 200,
            )
        except OSError, RuntimeError, TypeError, ValueError:
            result = _fault("shared_gateway_failure")
        except BaseException:
            if entry is not None:
                await asyncio.shield(self.pool.release(entry))
            raise
        if entry is not None:
            await self.pool.release(entry)
        return result


class PinnedBackend(SharedBackend):
    """Keep one admitted binding, including its transported host identity."""

    pinned = True

    def __init__(self, selection):
        self.selection = selection
        self._known_projects = {}
        self.frontier = None
        self.pool = SharedProjectPool(
            1,
            partial(
                ProjectToolSession,
                workbench_storage=os.getenv("ANECHOIC_WORKBENCH_STORAGE"),
                journal_storage=os.getenv("ANECHOIC_JOURNAL_STORAGE"),
            ),
        )

    async def initialize(self):
        entry = await self.pool.acquire(self.selection)
        try:
            self.frontier = SharedToolFrontier(
                tools={
                    tool["name"]: ToolContract(
                        public_tool(tool, required=False),
                        contract_digest(tool),
                    )
                    for tool in native_tools(entry.gateway)
                }
            )
            self.gateway = entry.gateway
        finally:
            await self.pool.release(entry)

    def status(self):
        return {
            "pid": os.getpid(),
            "initialized": self.frontier is not None and self.gateway.ready,
            "instance_id": self.selection.instance_id,
        }

    def _current_config(self):
        pass

    def _source(self, arguments):
        return arguments.get("project_root", str(self.selection.root))

    def select(self, value):
        selected = self.selection
        if value is not None and not self._accepts(value):
            raise SharedProjectRefusal("invalid_project_root")
        return selected

    def _accepts(self, value):
        return isinstance(value, str) and (
            value == str(self.selection.root)
            or (
                self.selection.host_root is not None
                and value == str(self.selection.host_root)
            )
        )

    async def _lease(self, value, name):
        if not self._accepts(value):
            raise SharedProjectRefusal("invalid_project_root")
        return await self.pool.acquire(self.selection), self.selection


def create_app(config, gateway_factory=None, *, selection=None):
    backend = (
        SharedBackend(config, gateway_factory)
        if selection is None
        else PinnedBackend(selection)
    )

    @asynccontextmanager
    async def lifespan(_app):
        try:
            await backend.initialize()
            yield
        finally:
            await backend.close()

    async def health(_request):
        return JSONResponse({"result": backend.status()})

    async def catalog(_request):
        tools = [entry.tool for entry in backend.frontier.tools.values()]
        return JSONResponse({"result": {"tools": tools}})

    async def invoke(request):
        try:
            envelope = _envelope(await request.json(), pinned=backend.pinned)
        except SharedProjectRefusal as error:
            return _fault(str(error))
        except TypeError, ValueError:
            return _fault("invalid_tool_request")
        return await backend.dispatch(
            envelope,
            expected_instance=request.headers.get(
                "X-Anechoic-Project-Instance"
            ),
            stream=request.headers.get("accept") == "application/x-ndjson",
        )

    return Starlette(
        lifespan=lifespan,
        routes=[
            Route("/health", health),
            Route("/", catalog),
            Route("/selection", backend.select_project, methods=["POST"]),
            Route(
                "/lifecycle-lease",
                backend.lease_tool_context,
                methods=["POST"],
            ),
            Route("/", invoke, methods=["POST"]),
        ],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--socket", required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--host-settings")
    mode.add_argument("--project-root")
    parser.add_argument("--control-root")
    parser.add_argument("--instance-id")
    parser.add_argument("--host-project-root")
    args = parser.parse_args()
    socket = _socket_path(args.socket)
    stopped = threading.Event()
    state = {}
    with _launch_stop(state, stopped) as request_stop:
        _serve_broker(args, socket, stopped, state, request_stop)


def _serve_broker(args, socket, stopped, state, request_stop):
    selection = config = None
    if args.project_root is not None:
        try:
            selection = select_runtime_project(
                args.project_root,
                args.control_root,
                instance_id=args.instance_id,
                host_root=args.host_project_root,
            )
        except RuntimeError:
            if stopped.is_set():
                return
            raise
    else:
        config = load_host_runtime_config(args.host_settings)
    server = _OwnerServer(
        uvicorn.Config(
            create_app(config, selection=selection),
            uds=str(socket),
            log_level="warning",
        ),
        request_stop=request_stop,
    )
    state["server"] = server
    if not stopped.is_set():
        server.run()


if __name__ == "__main__":
    main()
