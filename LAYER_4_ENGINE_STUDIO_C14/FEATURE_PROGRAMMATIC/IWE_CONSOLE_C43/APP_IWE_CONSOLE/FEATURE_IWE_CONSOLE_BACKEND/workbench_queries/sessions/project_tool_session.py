"""Own one pinned Project's private Backend and raw Tool protocol."""

import asyncio
from contextlib import asynccontextmanager
import json
import os
import secrets
import stat
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import UUID

import httpx2
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    SELECTED_LAUNCH_HEADER,
)

_MODULE = (
    "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.backend_proce"
    "ss"
)


class ToolProtocolError(RuntimeError):
    def __init__(self, code, message, tool_result=None, *, status_code=200):
        self.code = code
        self.tool_result = tool_result
        self.status_code = status_code
        super().__init__(message)


class ProjectToolSession:
    def __init__(
        self, root, *, selection, workbench_storage=None, journal_storage=None
    ):
        self.root = Path(root)
        self.selection = selection
        self._workbench_storage = workbench_storage
        self._journal_storage = journal_storage
        self._directory = None
        self._process = None
        self._http = None
        self._closed = False
        self._close_settled = False
        self._close_lock = asyncio.Lock()
        self.tools = ()
        self.tool_blacklist = frozenset()
        self._catalog_digest = None
        self._selected_launch_id = None
        self._socket_path = None
        self._socket_identity = None
        self._tool_context_token = secrets.token_urlsafe(32)

    @property
    def ready(self):
        return (
            not self._closed
            and self._catalog_digest is not None
            and self._process is not None
            and self._process.poll() is None
        )

    @property
    def pid(self):
        return self._process.pid if self.ready else None

    def _start(self, socket):
        engine = Path(__file__).resolve().parents[6]
        root = engine.parent
        paths = (engine,)
        environment = {
            **os.environ,
            "PYTHONPATH": os.pathsep.join(map(str, paths)),
            "ANECHOIC_TOOL_CONTEXT_TOKEN": self._tool_context_token,
        }
        selection = self.selection
        command = [sys.executable, "-B", "-P", "-m", _MODULE]
        command += [
            "--socket",
            str(socket),
            "--project-root",
            str(selection.root),
        ]
        command += ["--control-root", selection.control_relative.as_posix()]
        command += ["--instance-id", selection.instance_id]
        command += ["--manifest-sha256", selection.manifest_sha256]
        if selection.host_root is not None:
            command += ["--host-project-root", str(selection.host_root)]
        if self._workbench_storage is not None:
            command += ["--default-workbench-storage", self._workbench_storage]
        if self._journal_storage is not None:
            command += ["--default-journal-storage", self._journal_storage]
        return subprocess.Popen(
            command, cwd=root, env=environment, stdin=subprocess.PIPE, stdout=2
        )

    async def initialize(self):
        if self._closed or self._process is not None:
            raise RuntimeError(
                "Project Tool session already started or closed"
            )
        try:
            self._directory = TemporaryDirectory(
                prefix="anechoic-api-", dir="/tmp"
            )
            socket = Path(self._directory.name).resolve() / "api.sock"
            self._socket_path = socket
            self._http = httpx2.AsyncClient(
                transport=httpx2.AsyncHTTPTransport(uds=str(socket)),
                base_url="http://anechoic-backend",
                trust_env=False,
                timeout=None,
            )
            self._process = self._start(socket)
            await self._await_ready()
        except BaseException:
            await self.close()
            raise

    async def _await_ready(self):
        expected = {
            "ready": True,
            "instance_id": self.selection.instance_id,
            "manifest_sha256": self.selection.manifest_sha256,
            "pid": self._process.pid,
        }
        while self._process.poll() is None:
            try:
                response = await self._http.get("/health")
            except httpx2.TransportError:
                await asyncio.sleep(0.05)
                continue
            try:
                observed = response.json()
            except ValueError as error:
                raise RuntimeError(
                    "Invalid Backend health response"
                ) from error
            if (
                response.status_code != 200
                or not isinstance(observed, dict)
                or any(
                    observed.get(key) != value
                    for key, value in expected.items()
                )
                or not isinstance(observed.get("kernel_pid"), int)
            ):
                raise RuntimeError(
                    ("Workbench Backend reported a different Project binding")
                )
            if "selected_launch_id" in observed:
                self._selected_launch_id = self._validated_launch(
                    observed["selected_launch_id"]
                )
                self._socket_identity = self._socket_identity_now()
            catalog, digest = await self._catalog()
            self.tools = tuple(catalog["tools"])
            self.tool_blacklist = frozenset(catalog["blacklist"])
            self._catalog_digest = digest
            return
        raise RuntimeError("Workbench Backend did not start")

    @staticmethod
    def _response(response):
        try:
            envelope = response.json()
        except ValueError as error:
            raise ToolProtocolError(
                "tool_runtime_failure", "Invalid Backend response"
            ) from error
        if (
            response.is_success
            and isinstance(envelope, dict)
            and set(envelope) == {"result"}
            and isinstance(envelope["result"], dict)
        ):
            return envelope["result"]
        if isinstance(envelope, dict) and set(envelope) == {"error"}:
            fault = envelope["error"]
            if (
                isinstance(fault, dict)
                and set(fault)
                in ({"code", "message"}, {"code", "message", "tool_result"})
                and isinstance(fault["code"], str)
                and isinstance(fault["message"], str)
            ):
                result = fault.get("tool_result")
                if "tool_result" not in fault or (
                    isinstance(result, dict)
                    and set(result) == {"outcome", "diagnostics"}
                    and isinstance(result["outcome"], str)
                    and result["outcome"] in {"rejected", "failed"}
                    and isinstance(result["diagnostics"], list)
                    and all(
                        isinstance(item, str) for item in result["diagnostics"]
                    )
                ):
                    raise ToolProtocolError(
                        fault["code"],
                        fault["message"],
                        result,
                        status_code=response.status_code,
                    )
        raise ToolProtocolError(
            "tool_runtime_failure", "Invalid Backend response"
        )

    @property
    def selected_launch_id(self):
        return self._selected_launch_id

    @staticmethod
    def _validated_launch(value):
        try:
            if isinstance(value, str):
                key = UUID(value)
                if key.int and str(key) == value:
                    return value
        except ValueError:
            pass
        raise ToolProtocolError(
            "tool_registry_stale", "Invalid selected launch identity"
        )

    def _socket_identity_now(self):
        try:
            info = self._socket_path.lstat()
        except OSError as error:
            raise ToolProtocolError(
                "tool_registry_stale", "Project Backend socket unavailable"
            ) from error
        if not stat.S_ISSOCK(info.st_mode):
            raise ToolProtocolError(
                "tool_registry_stale", "Project Backend socket changed"
            )
        return info.st_dev, info.st_ino

    def _checked_selected_backend(self, process, http):
        if (
            not self.ready
            or self._process is not process
            or self._http is not http
            or self._socket_identity_now() != self._socket_identity
        ):
            raise ToolProtocolError(
                "tool_registry_stale", "Selected Backend changed"
            )

    async def selected_candidate(self, selection):
        process, http = self._process, self._http
        self._checked_selected_backend(process, http)
        try:
            health = await http.get("/health")
            observed = self._response_health(health)
            if (
                observed["instance_id"] != selection.instance_id
                or observed["manifest_sha256"] != selection.manifest_sha256
                or observed["pid"] != process.pid
            ):
                raise ToolProtocolError(
                    "tool_registry_stale", "Selected Project binding changed"
                )
            launch = self._validated_launch(observed["selected_launch_id"])
            catalog, digest = await self._catalog(
                instance_id=selection.instance_id, expected_launch=launch
            )
        except (httpx2.HTTPError, KeyError, ValueError) as error:
            raise ToolProtocolError(
                "tool_runtime_failure", "Selected Backend unavailable"
            ) from error
        self._checked_selected_backend(process, http)
        return launch, catalog, digest

    @staticmethod
    def _response_health(response):
        value = response.json()
        if (
            response.status_code != 200
            or not isinstance(value, dict)
            or value.get("ready") is not True
            or type(value.get("pid")) is not int
            or type(value.get("kernel_pid")) is not int
            or value["kernel_pid"] <= 0
        ):
            raise ToolProtocolError(
                "tool_runtime_failure", "Selected Backend unavailable"
            )
        return value

    def adopt_selected(self, selection, launch, catalog, digest):
        self._checked_selected_backend(self._process, self._http)
        if launch == self._selected_launch_id:
            if self.selection != selection or self._catalog_digest != digest:
                raise ToolProtocolError(
                    "tool_registry_stale", "Selected launch binding changed"
                )
            return
        self.selection = selection
        self.tools = tuple(catalog["tools"])
        self.tool_blacklist = frozenset(catalog["blacklist"])
        self._catalog_digest = digest
        self._selected_launch_id = launch

    @staticmethod
    def _selected_request(launch):
        return (
            {"headers": {SELECTED_LAUNCH_HEADER: launch}}
            if launch is not None
            else {}
        )

    async def _catalog(self, *, instance_id=None, expected_launch=None):
        try:
            response = await self._http.get(
                "/",
                params={
                    "instance_id": instance_id or self.selection.instance_id
                },
                **self._selected_request(
                    expected_launch or self._selected_launch_id
                ),
            )
        except httpx2.HTTPError as error:
            raise ToolProtocolError(
                "tool_runtime_failure", "Backend unavailable"
            ) from error
        catalog = self._response(response)
        if (
            set(catalog) != {"tools", "blacklist"}
            or not isinstance(catalog["tools"], list)
            or not all(
                isinstance(tool, dict) and isinstance(tool.get("name"), str)
                for tool in catalog["tools"]
            )
            or len({tool["name"] for tool in catalog["tools"]})
            != len(catalog["tools"])
            or not isinstance(catalog["blacklist"], list)
            or not all(isinstance(name, str) for name in catalog["blacklist"])
            or len(set(catalog["blacklist"])) != len(catalog["blacklist"])
        ):
            raise ToolProtocolError(
                "tool_runtime_failure", "Invalid Backend catalog"
            )
        canonical = {
            "tools": sorted(catalog["tools"], key=lambda tool: tool["name"]),
            "blacklist": sorted(catalog["blacklist"]),
        }
        return catalog, json.dumps(
            canonical,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        )

    async def ensure_current(self):
        if not self.ready:
            raise ToolProtocolError(
                "tool_runtime_failure", "Backend unavailable"
            )
        _, digest = await self._catalog()
        if digest != self._catalog_digest:
            raise ToolProtocolError(
                "tool_registry_stale", "Tool registry changed"
            )

    async def tool_context(self):
        if not self.ready:
            raise ToolProtocolError(
                "tool_runtime_failure", "Backend unavailable"
            )
        try:
            response = await self._http.get(
                "/tool-context",
                params={"instance_id": self.selection.instance_id},
                headers={
                    "X-Anechoic-Tool-Context-Token": self._tool_context_token
                },
            )
            value = self._response(response)
            expected = {
                "root": str(self.selection.root),
                "control_root": str(self.selection.control_root),
                "manifest_path": str(self.selection.manifest_path),
                "project_prefix": self.selection.project_prefix,
                "manifest_sha256": self.selection.manifest_sha256,
            }
            socket = value.get("database_socket")
            if (
                set(value) != {"instance_id", "database_socket", "binding"}
                or value["instance_id"] != self.selection.instance_id
                or value["binding"] != expected
                or not isinstance(socket, str)
                or not Path(socket).is_absolute()
            ):
                raise ValueError("Invalid Tool context")
            return value
        except (httpx2.HTTPError, TypeError, ValueError) as error:
            raise ToolProtocolError(
                "tool_runtime_failure", "Invalid Backend Tool context"
            ) from error

    def _tool_result(self, response):
        result = self._response(response)
        if (
            set(result) != {"value", "text"}
            or not isinstance(result["value"], dict)
            or (
                result["text"] is not None
                and not isinstance(result["text"], str)
            )
        ):
            raise ToolProtocolError(
                "tool_runtime_failure", "Invalid Backend response"
            )
        return result

    async def call_tool(
        self,
        name,
        arguments,
        *,
        session_id=None,
        public_base_url=None,
        asserted_project_root=None,
        expected_launch=None,
    ):
        if (
            expected_launch is not None
            and expected_launch != self._selected_launch_id
        ):
            raise ToolProtocolError(
                "tool_registry_stale", "Selected launch changed"
            )
        if not self.ready:
            raise ToolProtocolError(
                "tool_runtime_failure", "Backend unavailable"
            )
        operation = asyncio.create_task(
            self._http.post(
                "/",
                json={
                    "name": name,
                    "arguments": arguments,
                    "instance_id": self.selection.instance_id,
                    "session_id": session_id,
                    "public_base_url": public_base_url,
                    "asserted_project_root": asserted_project_root,
                },
                **self._selected_request(
                    expected_launch or self._selected_launch_id
                ),
            )
        )
        try:
            response = await asyncio.shield(operation)
        except asyncio.CancelledError:
            await asyncio.gather(operation, return_exceptions=True)
            raise
        except httpx2.HTTPError as error:
            raise ToolProtocolError(
                "tool_runtime_failure", "Backend unavailable"
            ) from error
        return self._tool_result(response)

    @asynccontextmanager
    async def astream_tool(
        self,
        name,
        arguments,
        *,
        session_id=None,
        public_base_url=None,
        asserted_project_root=None,
        expected_launch=None,
    ):
        """Keep the exact Project Backend response owned until it settles."""
        if (
            expected_launch is not None
            and expected_launch != self._selected_launch_id
        ):
            raise ToolProtocolError(
                "tool_registry_stale", "Selected launch changed"
            )
        if not self.ready or self._http is None:
            raise ToolProtocolError(
                "tool_runtime_failure", "Backend unavailable"
            )
        process, http = self._process, self._http
        self._checked_selected_backend(process, http)
        headers = {"Accept": "application/x-ndjson"}
        headers.update(
            self._selected_request(
                expected_launch or self._selected_launch_id
            ).get("headers", {})
        )
        try:
            async with http.stream(
                "POST",
                "/",
                headers=headers,
                json={
                    "name": name,
                    "arguments": arguments,
                    "instance_id": self.selection.instance_id,
                    "session_id": session_id,
                    "public_base_url": public_base_url,
                    "asserted_project_root": asserted_project_root,
                },
            ) as response:
                self._checked_selected_backend(process, http)
                if (
                    response.status_code != 200
                    or response.headers.get("content-type", "")
                    .split(";", 1)[0]
                    .lower()
                    != "application/x-ndjson"
                ):
                    raise ToolProtocolError(
                        "tool_runtime_failure", "Backend stream refused"
                    )
                yield response
        except httpx2.HTTPError as error:
            raise ToolProtocolError(
                "tool_runtime_failure", "Backend stream unavailable"
            ) from error

    async def close(self):
        async with self._close_lock:
            if self._closed:
                if not self._close_settled:
                    raise RuntimeError(
                        "Project Tool session settlement is unconfirmed"
                    )
                return
            self._closed = True
            try:
                if self._http is not None:
                    await self._http.aclose()
            finally:
                if self._process is not None:
                    process = self._process
                    if process.stdin is not None:
                        process.stdin.close()
                    status = await asyncio.to_thread(process.wait)
                    if status != 0:
                        raise RuntimeError(
                            "Project Tool session exited without confirmed shutdown"
                        )
                if self._directory is not None:
                    self._directory.cleanup()
            self._close_settled = True
