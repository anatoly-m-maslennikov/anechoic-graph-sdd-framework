"""Expose the shared Tool contract through the pinned Workbench peer."""

import asyncio
import argparse
import json
import os
import re
import stat
from contextlib import asynccontextmanager
from pathlib import Path

import httpx2
import uvicorn
import anyio
from mcp import types
from pydantic import ValidationError
from starlette.applications import Starlette
from starlette.responses import JSONResponse, StreamingResponse
from starlette.routing import Route

from FEATURE_PROGRAMMATIC.tool_http_contract.tool_http_contract__shared import (
    Invocation,
)
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    http_log_config,
    http_log_level,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared import (
    descriptors as lifecycle_descriptors,
    invoke_current as invoke_lifecycle,
)

from . import workbench_web
from .web_support import SharedGatewayRefusal, ToolProtocolError

_LIMIT = 65536
_INSTANCE = re.compile(r"[0-9a-f]{64}\Z")
_LOOPBACK = re.compile(r"(?:127\.0\.0\.1|localhost|\[::1\])(?::\d+)?\Z")
_FRONTEND = (
    Path(__file__).resolve().parents[1]
    / "IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_FRONTEND/dist"
)


def _fault(code, status=200):
    return JSONResponse(
        {
            "error": {"code": code, "message": code, "scope": "project"},
            "project": None,
        },
        status_code=status,
    )


def _receipt_mismatch():
    code = "project_receipt_mismatch"
    message = "The API receipt does not identify the selected Project."
    return JSONResponse(
        {
            "error": {
                "code": code,
                "message": message,
                "scope": "tool",
                "tool_result": {
                    "outcome": "failed",
                    "diagnostics": [f"{code}: {message}"],
                },
            },
            "project": None,
        },
        status_code=502,
    )


def _receipt(value, expected):
    return (
        isinstance(value, dict)
        and set(value) == {"prefix", "instance_id"}
        and isinstance(value["prefix"], str)
        and bool(value["prefix"])
        and isinstance(value["instance_id"], str)
        and _INSTANCE.fullmatch(value["instance_id"]) is not None
        and (expected is None or value["instance_id"] == expected)
    )


def _binding(value, project):
    if not isinstance(value, dict) or set(value) != {
        "root",
        "control_root",
        "manifest_path",
        "project_prefix",
        "manifest_sha256",
    }:
        return False
    if not all(isinstance(item, str) for item in value.values()):
        return False
    root, control, manifest = (
        Path(value[key]) for key in ("root", "control_root", "manifest_path")
    )
    return (
        all(
            path.is_absolute() and ".." not in path.parts
            for path in (root, control, manifest)
        )
        and control.is_relative_to(root)
        and manifest.is_relative_to(root)
        and value["project_prefix"] == project["prefix"]
        and _INSTANCE.fullmatch(value["manifest_sha256"]) is not None
    )


def _result(value, expected):
    if not isinstance(value, dict):
        return False
    project = value.get("project")
    if project is not None and not _receipt(project, expected):
        return False
    if set(value) == {"result", "project"}:
        result = value["result"]
        return (
            project is not None
            and isinstance(result, dict)
            and set(result) == {"value", "text"}
            and isinstance(result["value"], dict)
            and (result["text"] is None or isinstance(result["text"], str))
        )
    if set(value) != {"error", "project"} or not isinstance(
        value["error"], dict
    ):
        return False
    error = value["error"]
    if not all(
        isinstance(error.get(key), str) for key in ("code", "message", "scope")
    ):
        return False
    if error["scope"] == "project":
        return set(error) == {"code", "message", "scope"}
    return (
        error["scope"] == "tool"
        and set(error) == {"code", "message", "scope", "tool_result"}
        and (
            error["tool_result"] is None
            or isinstance(error["tool_result"], dict)
        )
    )


async def _body(request, *, limit=_LIMIT):
    types = request.headers.getlist("content-type")
    if (
        len(types) != 1
        or types[0].partition(";")[0].strip().lower() != "application/json"
    ):
        raise ValueError("application/json required")
    result = bytearray()
    async for part in request.stream():
        if limit is not None and len(result) + len(part) > limit:
            raise ValueError("request too large")
        result.extend(part)
    return result


def _origin(request):
    host = request.headers.get("host", "")
    if not _LOOPBACK.fullmatch(host):
        return None
    origin = f"{request.url.scheme}://{host}"
    sent = request.headers.getlist("origin")
    if sent and sent != [origin]:
        return None
    if not sent and request.headers.get("sec-fetch-site") in {
        "cross-site",
        "same-site",
    }:
        return None
    return origin


async def _invoke_direct(request, data, content, forwarded, headers):
    try:
        with anyio.CancelScope(shield=True):
            async with request.app.state.peer.stream(
                "POST",
                "/lifecycle-lease",
                content=content,
                headers=forwarded,
            ) as lease:
                lines = lease.aiter_lines()
                line = await anext(lines)
                if len(line) > _LIMIT:
                    raise ValueError("Invalid Tool lease")
                acquired = json.loads(line)
                if "error" in acquired:
                    if _result(acquired, headers[0] if headers else None):
                        return JSONResponse(
                            acquired, status_code=lease.status_code
                        )
                    raise ValueError("Invalid Tool lease")
                project, context = (
                    acquired["project"],
                    acquired["result"],
                )
                expected = headers[0] if headers else None
                if not _receipt(project, expected) or not isinstance(
                    context, dict
                ):
                    return _receipt_mismatch()
                binding, database = (
                    context["binding"],
                    context["database_socket"],
                )
                if (
                    context.get("instance_id") != project["instance_id"]
                    or not _binding(binding, project)
                    or not isinstance(database, str)
                    or not Path(database).is_absolute()
                ):
                    raise ValueError("Invalid Tool lease")
                arguments = {
                    key: value
                    for key, value in data.arguments.items()
                    if key != "project_root"
                }
                result = await invoke_lifecycle(
                    data.name,
                    arguments,
                    database,
                    binding,
                    project["instance_id"],
                )
                if "result" in result:
                    return JSONResponse(
                        {
                            "result": result["result"],
                            "project": project,
                        }
                    )
                error = result["error"]
                return JSONResponse(
                    {
                        "error": {**error, "scope": "tool"},
                        "project": project,
                    }
                )
    except (
        httpx2.HTTPError,
        StopAsyncIteration,
        KeyError,
        TypeError,
        ValueError,
    ):
        return _fault("shared_gateway_failure", status=503)


async def exchange(
    request, method, path, *, expected=None, validate=False, **kwargs
):
    try:
        response = await request.app.state.peer.request(method, path, **kwargs)
        value = response.json()
        if not isinstance(value, dict):
            raise ValueError("Invalid Workbench response")
        if validate:
            project = value.get("project")
            if (project is not None and not _receipt(project, expected)) or (
                "result" in value and project is None
            ):
                return _receipt_mismatch()
            if "result" in value and not response.is_success:
                raise ValueError("Invalid Workbench Tool response")
            if not _result(value, expected):
                raise ValueError("Invalid Workbench Tool response")
        return JSONResponse(value, status_code=response.status_code)
    except httpx2.HTTPError, ValueError:
        return _fault("shared_gateway_failure", status=503)


async def health(request):
    return await exchange(request, "GET", "/health")


async def select(request):
    try:
        data = await _body(request)
    except ValueError:
        return _fault("invalid_project_root")
    return await exchange(
        request,
        "POST",
        "/selection",
        content=bytes(data),
        headers={"content-type": "application/json"},
    )


async def catalog(request):
    try:
        response = await request.app.state.peer.get("/")
        value = response.json()
        if not isinstance(value, dict):
            raise ValueError("Invalid Tool catalog")
        if "error" in value and _result(value, None):
            return JSONResponse(value, status_code=response.status_code)
        result = value.get("result")
        if (
            not response.is_success
            or set(value) != {"result"}
            or not isinstance(result, dict)
            or set(result) != {"tools"}
            or not isinstance(result["tools"], list)
        ):
            raise ValueError("Invalid Tool catalog")
        for tool in result["tools"]:
            types.Tool.model_validate(tool)
        return JSONResponse(value, status_code=response.status_code)
    except httpx2.HTTPError, ValueError, TypeError, ValidationError:
        return _fault("shared_gateway_failure", status=503)


async def _invocation_body(request, origin, *, internal):
    pinned = request.app.state.pinned
    limit = None if pinned and internal else _LIMIT
    data = Invocation.model_validate_json(await _body(request, limit=limit))
    if any(
        value is not None and not value.strip()
        for value in (data.session_id, data.public_base_url)
    ):
        raise ValueError("invalid Tool request")
    if origin is not None:
        data.public_base_url = origin + "/"
    content = json.dumps(
        data.model_dump(),
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    ).encode()
    if not pinned and len(content) > _LIMIT:
        raise ValueError("request too large")
    return data, content


class _QueryFrames:
    def __init__(self, expected):
        self.expected = expected
        self.project_seen = False
        self.state = "start"
        self.width = None
        self.count = 0
        self.terminal = None

    def accept(self, frame):
        if not isinstance(frame, dict):
            raise ToolProtocolError(
                "tool_runtime_failure", "Invalid query stream frame"
            )
        if not self.project_seen:
            if (
                set(frame) != {"type", "project"}
                or frame["type"] != "project"
                or not _receipt(frame["project"], self.expected)
            ):
                raise ToolProtocolError(
                    "project_receipt_mismatch", "Project receipt differs"
                )
            self.project_seen = True
            return None
        kind = frame.get("type")
        if (
            self.state == "start"
            and kind == "columns"
            and set(frame) == {"type", "columns"}
            and isinstance(frame["columns"], list)
        ):
            self.width, self.state = len(frame["columns"]), "rows"
            return frame
        if (
            self.state == "rows"
            and kind == "row"
            and set(frame) == {"type", "values"}
            and isinstance(frame["values"], list)
            and len(frame["values"]) == self.width
        ):
            self.count += 1
            return frame
        if (
            self.state == "rows"
            and kind == "done"
            and set(frame) == {"type", "row_count"}
            and type(frame["row_count"]) is int
            and frame["row_count"] == self.count
        ):
            self.state, self.terminal = "done", frame
            return None
        if (
            self.state in {"start", "rows"}
            and kind == "error"
            and set(frame) == {"type", "code", "message"}
            and isinstance(frame["code"], str)
            and isinstance(frame["message"], str)
        ):
            self.state, self.terminal = "done", frame
            return None
        raise ToolProtocolError(
            "tool_runtime_failure", "Invalid query stream sequence"
        )

    def finish(self, remaining):
        if remaining or not self.project_seen or self.state != "done":
            raise ToolProtocolError(
                "tool_runtime_failure", "Query stream outcome unknown"
            )
        return self.terminal


async def _query_stream(peer, content, headers, expected):
    """Validate the Project receipt and forward one complete framed Run."""
    forwarded = {**headers, "accept": "application/x-ndjson"}
    async with peer.stream(
        "POST", "/", content=content, headers=forwarded
    ) as response:
        if (
            response.status_code != 200
            or response.headers.get("content-type", "")
            .split(";", 1)[0]
            .lower()
            != "application/x-ndjson"
        ):
            raise ToolProtocolError(
                "tool_runtime_failure", "Query stream refused"
            )
        buffer = bytearray()
        frames = _QueryFrames(expected)
        async for chunk in response.aiter_bytes(chunk_size=65536):
            buffer.extend(chunk)
            while b"\n" in buffer:
                line, _, rest = buffer.partition(b"\n")
                buffer = bytearray(rest)
                if len(line) > 8 * 1024 * 1024:
                    raise ToolProtocolError(
                        "tool_runtime_failure",
                        "Query stream frame exceeds limit",
                    )
                frame = frames.accept(json.loads(line))
                if frame is not None:
                    yield frame
            if len(buffer) > 8 * 1024 * 1024:
                raise ToolProtocolError(
                    "tool_runtime_failure", "Query stream frame exceeds limit"
                )
        yield frames.finish(buffer)


def _public_query_stream(source):
    async def frames():
        try:
            async for frame in source:
                yield (
                    json.dumps(
                        frame,
                        ensure_ascii=False,
                        allow_nan=False,
                        separators=(",", ":"),
                    )
                    + "\n"
                ).encode()
                await asyncio.sleep(0)
        except ToolProtocolError, httpx2.HTTPError, OSError, ValueError:
            yield b'{"type":"error","code":"workbench_unavailable","message":"Query stream failed"}\n'
        finally:
            with anyio.CancelScope(shield=True):
                await source.aclose()

    return StreamingResponse(frames(), media_type="application/x-ndjson")


async def invoke(request):
    host = request.headers.get("host", "")
    internal = host == "anechoic-backend"
    origin = _origin(request) if not internal else None
    if not internal and origin is None:
        return _fault("origin_rejected", status=403)
    headers = request.headers.getlist("x-anechoic-project-instance")
    if headers and (len(headers) != 1 or not _INSTANCE.fullmatch(headers[0])):
        return _fault("project_declarations_stale")
    try:
        data, content = await _invocation_body(
            request, origin, internal=internal
        )
    except ValueError, ValidationError, RecursionError:
        return _fault("invalid_tool_request")
    forwarded = {"content-type": "application/json"}
    if headers:
        forwarded["x-anechoic-project-instance"] = headers[0]
    if request.headers.get("accept") == "application/x-ndjson":
        if data.name != "query_run" or len(headers) != 1:
            return _fault("invalid_tool_request")
        return _public_query_stream(
            _query_stream(
                request.app.state.peer, content, forwarded, headers[0]
            )
        )
    if (
        request.app.state.direct_lifecycle
        and data.name in lifecycle_descriptors()
    ):
        return await _invoke_direct(request, data, content, forwarded, headers)
    return await exchange(
        request,
        "POST",
        "/",
        content=content,
        headers=forwarded,
        expected=headers[0] if headers else None,
        validate=True,
    )


class WebGateway:
    def __init__(self):
        self.app = None

    async def select_project(self, root):
        try:
            response = await self.app.state.peer.post(
                "/selection", json={"project_root": root}
            )
            value = response.json()
            if not isinstance(value, dict):
                raise ValueError("Invalid Project selection")
            if "error" in value:
                raise SharedGatewayRefusal(value["error"]["code"])
            result = value["result"]
            if not response.is_success or not isinstance(result, dict):
                raise ValueError("Invalid Project selection")
            instance = result.get("instance_id")
            if not isinstance(instance, str) or not _INSTANCE.fullmatch(
                instance
            ):
                raise ValueError("Invalid Project selection")
            return result
        except (
            httpx2.HTTPError,
            KeyError,
            TypeError,
            ValueError,
        ) as error:
            if isinstance(error, SharedGatewayRefusal):
                raise
            raise ToolProtocolError(
                "tool_runtime_failure", "Backend unavailable"
            ) from error

    async def astream_tool(
        self,
        name,
        arguments,
        *,
        public_base_url=None,
        project_instance_id=None,
    ):
        if (
            name != "query_run"
            or not isinstance(project_instance_id, str)
            or not _INSTANCE.fullmatch(project_instance_id)
        ):
            raise ToolProtocolError(
                "tool_runtime_failure", "Query stream unavailable"
            )
        content = json.dumps(
            {
                "name": name,
                "arguments": arguments,
                "session_id": None,
                "public_base_url": public_base_url,
            },
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
        ).encode()
        if len(content) > _LIMIT:
            raise ToolProtocolError(
                "tool_runtime_failure", "Query request exceeds limit"
            )
        source = _query_stream(
            self.app.state.peer,
            content,
            {
                "content-type": "application/json",
                "x-anechoic-project-instance": project_instance_id,
            },
            project_instance_id,
        )
        try:
            async for frame in source:
                yield frame
        finally:
            with anyio.CancelScope(shield=True):
                await source.aclose()

    async def call_tool(
        self,
        name,
        arguments,
        *,
        public_base_url=None,
        project_instance_id=None,
    ):
        async with httpx2.AsyncClient(
            transport=httpx2.ASGITransport(app=self.app),
            base_url="http://anechoic-backend",
        ) as client:
            response = await client.post(
                "/",
                json={
                    "name": name,
                    "arguments": arguments,
                    "session_id": None,
                    "public_base_url": public_base_url,
                },
                headers={"X-Anechoic-Project-Instance": project_instance_id},
            )
        value = response.json()
        if "result" in value:
            return value["result"]
        error = value.get("error", {})
        if error.get("scope") == "project":
            raise SharedGatewayRefusal(
                error.get("code", "shared_gateway_failure")
            )
        raise ToolProtocolError(
            error.get("code", "tool_runtime_failure"),
            error.get("message", "Backend unavailable"),
            error.get("tool_result"),
            status_code=response.status_code,
        )


def create_app(workbench_socket, *, frontend=None, pinned=False):
    frontend = _FRONTEND if frontend is None else Path(frontend)

    @asynccontextmanager
    async def lifespan(app):
        async with httpx2.AsyncClient(
            transport=httpx2.AsyncHTTPTransport(uds=str(workbench_socket)),
            base_url="http://workbench",
            trust_env=False,
            timeout=None,
        ) as peer:
            app.state.peer = peer
            yield

    gateway = WebGateway()
    app = Starlette(
        lifespan=lifespan,
        routes=[
            Route("/health", health),
            Route("/selection", select, methods=["POST"]),
            Route("/", catalog),
            Route("/", invoke, methods=["POST"]),
            *workbench_web.routes(
                gateway, shared=not pinned, frontend=frontend
            ),
        ],
    )
    app.state.direct_lifecycle = (
        os.environ.get("ANECHOIC_DATABASE_KERNEL") != "C115"
    )
    gateway.app = app
    app.state.pinned = pinned
    return app


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--socket", required=True)
    parser.add_argument("--workbench-socket", required=True)
    parser.add_argument("--pinned", action="store_true")
    args = parser.parse_args()
    path, peer = Path(args.socket), Path(args.workbench_socket)
    parent = path.parent
    info = parent.stat()
    peer_info = peer.lstat()
    if (
        not path.is_absolute()
        or str(path) != args.socket
        or path.exists()
        or path.is_symlink()
        or parent.resolve(strict=True) != parent
        or info.st_uid != os.getuid()
        or stat.S_IMODE(info.st_mode) & 0o077
        or peer.parent != parent
        or peer_info.st_uid != os.getuid()
        or not stat.S_ISSOCK(peer_info.st_mode)
    ):
        raise ValueError("Private socket directory is unavailable or unsafe")
    uvicorn.run(
        create_app(args.workbench_socket, pinned=args.pinned),
        uds=args.socket,
        access_log=False,
        log_config=http_log_config("API_BACKEND"),
        log_level=http_log_level(),
    )


if __name__ == "__main__":
    main()
