"""Helpers for the retained Workbench HTTP routes."""

import logging
import re
from pathlib import Path

IWE_CONSOLE_PATH = "/anechoic/iwe-console"
WORKBENCH_PATH = "/anechoic/workbench"
PROJECT_API_PATH = "/anechoic/{project_name}/api"


class ToolProtocolError(RuntimeError):
    def __init__(self, code, message, tool_result=None, *, status_code=200):
        self.code, self.tool_result, self.status_code = (
            code,
            tool_result,
            status_code,
        )
        super().__init__(message)


class SharedGatewayRefusal(ValueError):
    pass


def warning(code):
    try:
        logging.getLogger(__name__).warning("%s", code)
    except Exception:
        return "technical diagnostic emission failed"
    return None


def valid_project_instance(value):
    return (
        isinstance(value, str)
        and re.fullmatch(r"[0-9a-f]{64}", value) is not None
    )


def native_arguments(arguments, selection, root):
    if not isinstance(arguments, dict) or "project_root" not in arguments:
        return arguments
    value = arguments["project_root"]
    if not isinstance(value, str) or not value or "\0" in value:
        raise ValueError("project_root must be a canonical bound Project root")
    path = Path(value)
    if (
        not path.is_absolute()
        or ".." in path.parts
        or path.as_posix() != value
    ):
        raise ValueError("project_root must be a canonical bound Project root")
    allowed = {str(root if selection is None else selection.root)}
    if (
        selection is not None
        and getattr(selection, "host_root", None) is not None
    ):
        allowed.add(str(selection.host_root))
    if value not in allowed:
        raise ValueError("project_root does not match the bound Project")
    return {
        key: item for key, item in arguments.items() if key != "project_root"
    }


async def json_body(request):
    content_types = request.headers.getlist("content-type")
    if (
        len(content_types) != 1
        or content_types[0].partition(";")[0].strip().lower()
        != "application/json"
    ):
        raise ValueError("application/json is required")
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > 65536:
            raise ValueError("invalid_tool_request")
        body.extend(chunk)
    return body


def request_origin(request):
    origin = f"{request.url.scheme}://{request.headers['host']}"
    sent = request.headers.getlist("origin")
    if sent and sent != [origin]:
        return None
    if not sent and request.headers.get("sec-fetch-site") in {
        "cross-site",
        "same-site",
    }:
        return None
    return origin
