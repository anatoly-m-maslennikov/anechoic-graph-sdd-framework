"""Transport adapter for the private shared Workbench Backend coordinator."""

from __future__ import annotations

import asyncio
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from typing import Any

import httpx2
from mcp import types

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.transport_support.transport_support__shared import (
    SharedGatewayRefusal,
    _raise_fault,
    _call_tool_exchange,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.backend_client import (
    ToolProtocolError,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.caller_context import (
    CallerContextError,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.health_observations import (
    HealthObservations,
)
from FEATURE_PROGRAMMATIC.tool_http_contract.tool_http_contract__shared import (
    TOOL_REST_PATH,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.runtime_request_context import (
    current_request_context,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.transport_support.transport_support__shared import (
    valid_project_instance,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.transport_support.transport_support__shared import (
    runtime_stack,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.transport_support.transport_support__shared import (
    _valid_fault,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.transport_support.transport_support__shared import (
    call_mcp,
    make_server,
    parse_tool_catalog,
    project_receipt_mismatch,
    record_observation,
    refusal,
    tool_failure,
    valid_project_receipt,
    valid_tool_response,
)
from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout


def _validated_reply(envelope, project_instance_id):
    receipt = envelope.get("project")
    if receipt is not None and (
        project_instance_id is None
        or not valid_project_receipt(receipt, project_instance_id)
    ):
        raise project_receipt_mismatch()
    if set(envelope) != {"result", "project"} and (
        set(envelope) != {"error", "project"}
        or not _valid_fault(envelope.get("error"))
    ):
        _raise_fault({})
    return receipt


class SharedBackendGateway:
    def __init__(self, config: Any, *, backend_socket=None) -> None:
        self.config = config
        self._backend_socket = backend_socket
        self.tools: list[types.Tool] = []
        self.ready = False
        self.health_observations = HealthObservations()
        self._directory = None
        self._process = None
        self._http = None
        self._lock = asyncio.Lock()

    async def initialize(self) -> None:
        async with self._lock:
            if self.ready:
                return
            try:
                runtime_stack()
                socket = await self._start_backend()
                self._http = httpx2.AsyncClient(
                    transport=httpx2.AsyncHTTPTransport(uds=str(socket)),
                    base_url="http://anechoic-backend",
                    trust_env=False,
                    timeout=None,
                )
                await self._wait_for_backend()
                await self._load_catalog()
            except BaseException:
                await self.close()
                raise

    async def _wait_for_backend(self):
        while True:
            process = self._process
            if process is not None and process.returncode is not None:
                raise RuntimeError("Shared Backend exited during startup")
            try:
                health = await self._request(
                    "GET", "/health", timeout=runtime_timeout("probe")
                )
                pid = health.get("pid")
                valid_pid = type(pid) is int and (
                    process is None or pid == process.pid
                )
                initialized = health.get("initialized")
                if not valid_pid or type(initialized) is not bool:
                    raise RuntimeError("Invalid Shared Backend readiness")
                if initialized is True and valid_pid:
                    return
            except ToolProtocolError as error:
                if not isinstance(error.__cause__, httpx2.TransportError):
                    raise
            await asyncio.sleep(0.05)

    async def _start_backend(self):
        if self._backend_socket is not None:
            return Path(self._backend_socket)
        self._directory = TemporaryDirectory(
            prefix="anechoic-shared-", dir="/tmp"
        )
        socket = Path(self._directory.name).resolve() / "api.sock"
        engine = Path(__file__).resolve().parents[4]
        environment = {
            **{k: v for k, v in os.environ.items() if k != "PYTHONHOME"},
            "PYTHONPATH": str(engine),
        }
        module = (
            "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.share"
            "d_backend_process"
        )
        command = [
            sys.executable,
            "-B",
            "-P",
            "-m",
            module,
            "--socket",
            str(socket),
        ]
        source = getattr(self.config, "source_path", self.config)
        if source is not None:
            command += ["--host-settings", str(source)]
        self._process = await asyncio.create_subprocess_exec(
            *command,
            cwd=engine.parent,
            env=environment,
            stdin=asyncio.subprocess.PIPE,
            stdout=sys.stderr,
        )
        return socket

    async def _load_catalog(self):
        catalog = await self._request("GET", TOOL_REST_PATH, timeout=None)
        self.tools = parse_tool_catalog(catalog)
        self.ready = True

    async def close(self) -> None:
        self.ready = False
        http, self._http = self._http, None
        process, self._process = self._process, None
        directory, self._directory = self._directory, None
        try:
            if http is not None:
                await http.aclose()
            if process is not None:
                if process.stdin is not None:
                    process.stdin.close()
                try:
                    await asyncio.wait_for(
                        process.wait(), runtime_timeout("drain")
                    )
                except TimeoutError:
                    process.terminate()
                    try:
                        await asyncio.wait_for(
                            process.wait(), runtime_timeout("shutdown")
                        )
                    except TimeoutError:
                        process.kill()
                        await process.wait()
        finally:
            if directory is not None:
                directory.cleanup()

    async def _exchange(self, method, path, **kwargs):
        if self._http is None:
            raise ToolProtocolError(
                "tool_runtime_failure", "Shared Backend unavailable"
            )
        try:
            response = await self._http.request(method, path, **kwargs)
        except httpx2.HTTPError as error:
            raise ToolProtocolError(
                "tool_runtime_failure", "Shared Backend unavailable"
            ) from error
        try:
            envelope = response.json()
        except ValueError as error:
            raise ToolProtocolError(
                "tool_runtime_failure", "Invalid Shared Backend response"
            ) from error
        if not isinstance(envelope, dict):
            raise ToolProtocolError(
                "tool_runtime_failure", "Invalid Shared Backend response"
            )
        return response.status_code, envelope

    async def tool_rest(self, method, **kwargs):
        return await self._exchange(method, TOOL_REST_PATH, **kwargs)

    async def _request(
        self, method: str, path: str, **kwargs: Any
    ) -> dict[str, Any]:
        status, envelope = await self._exchange(method, path, **kwargs)
        if 200 <= status < 300 and isinstance(envelope.get("result"), dict):
            return envelope["result"]
        _raise_fault(envelope)

    async def status(self) -> dict[str, Any]:
        status = await self._request(
            "GET", "/health", timeout=runtime_timeout("request")
        )
        return {**status, **self.health_observations.snapshot()}

    async def select_project(self, value: object) -> dict[str, Any]:
        selection = await self._request(
            "POST",
            "/selection",
            json={"project_root": value},
            timeout=runtime_timeout("request"),
        )
        instance = selection.get("instance_id")
        if not valid_project_instance(instance):
            raise ToolProtocolError(
                "tool_runtime_failure",
                "Invalid Shared Backend Project selection",
            )
        return selection

    async def call_tool(
        self,
        name: str,
        arguments: Any,
        *,
        public_base_url: str | None = None,
        project_instance_id: str | None = None,
    ) -> dict[str, Any]:
        response = error = project = None
        try:
            status, envelope, project_instance_id = await _call_tool_exchange(
                self,
                name,
                arguments,
                public_base_url,
                project_instance_id,
                current_request_context(),
            )
            project = _validated_reply(envelope, project_instance_id)
            result = envelope.get("result")
            if 200 <= status < 300 and valid_tool_response(result):
                if project is None:
                    raise project_receipt_mismatch()
                response = result["value"]
                return result
            try:
                _raise_fault(envelope)
            except ToolProtocolError as caught:
                if caught.tool_result is not None:
                    response = {**caught.tool_result, "is_error": True}
                raise
        except BaseException as caught:
            if response is None:
                error = caught
            raise
        finally:
            project = project if isinstance(project, dict) else {}
            self._record_tool_observation(
                name, arguments, response, error, project
            )

    def _record_tool_observation(
        self, name, arguments, response, error, project
    ):
        record_observation(
            self.health_observations,
            name,
            arguments,
            response,
            error,
            project_prefix=project.get("prefix"),
            project_instance_id=project.get("instance_id"),
        )

    async def call(self, context: Any, params: Any) -> types.CallToolResult:
        try:
            return await call_mcp(
                self.call_tool,
                context,
                params.name,
                getattr(params, "arguments", None),
            )
        except CallerContextError as error:
            return refusal(str(error))
        except SharedGatewayRefusal as error:
            return refusal(error.code)
        except ToolProtocolError as error:
            return tool_failure(error)

    def build_server(self):
        return make_server(lambda: self.tools if self.ready else [], self.call)


class PinnedBackendGateway(SharedBackendGateway):
    """Use the shared REST transport with a fixed, optional Project assertion."""

    def __init__(self, backend_socket):
        super().__init__(None, backend_socket=backend_socket)
        self.instance_id = None

    async def _wait_for_backend(self):
        await super()._wait_for_backend()
        selection = await self.select_project(None)
        self.instance_id = selection["instance_id"]

    async def call_tool(self, name, arguments, *, public_base_url=None):
        return await super().call_tool(
            name,
            arguments,
            public_base_url=public_base_url,
            project_instance_id=self.instance_id,
        )
