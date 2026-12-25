"""Relay requests to the ports held by the selected Project owner."""

from __future__ import annotations

import json
from typing import Protocol, runtime_checkable
from urllib.parse import urlsplit
from uuid import uuid4

from pydantic import ConfigDict, InstanceOf
from pydantic.dataclasses import dataclass

from ..TOOLS_C205.ATOM_REVISION_LIFECYCLE_TOOLS_C218.decision_files__shared import (
    DecisionFiles,
)
from ..TOOLS_C205.ATOM_REVISION_LIFECYCLE_TOOLS_C218.tool_catalog import (
    tool_catalog,
)
from .project_readiness_http import selected_owner

MAX_REQUEST = 32 * 1024


def error(code, exchange=None):
    return {"error": code, "exchange_id": exchange, "trace_id": uuid4().hex}


def invocation(headers, stream):
    length = int(headers.get("content-length", "0"))
    if not 0 < length <= MAX_REQUEST:
        raise ValueError("Unsupported request size")
    try:
        request = json.loads(stream.read(length))
    except (UnicodeError, ValueError) as issue:
        raise ValueError("Malformed invocation body") from issue
    if (
        not isinstance(request, dict)
        or request.keys() != {"name", "arguments", "exchange_id"}
        or not isinstance(request["exchange_id"], str)
        or not request["exchange_id"]
        or len(request["exchange_id"]) > 128
        or not isinstance(request["name"], str)
    ):
        raise ValueError("Invalid invocation envelope")
    return request


@runtime_checkable
class QueryDispatchPort(Protocol):
    @property
    def owner(self) -> object:
        """The Runtime-held owner of the admitted query port."""
        raise NotImplementedError

    def catalog(self) -> dict:
        """Return the C221 tool record."""
        raise NotImplementedError

    def invoke(self, exchange: str, arguments: dict) -> tuple[int, dict]:
        """Settle one correlated private query invocation."""
        raise NotImplementedError


@dataclass(
    frozen=True,
    config=ConfigDict(
        strict=True, extra="forbid", arbitrary_types_allowed=True
    ),
)
class ProjectToolPorts:
    lifecycle: DecisionFiles
    query: InstanceOf[QueryDispatchPort] | None = None


class ToolDispatch:
    def __init__(self, tools, index):
        self.index, self.tools = index, {}
        for instance, tool in tools.items():
            ports = (
                tool
                if isinstance(tool, ProjectToolPorts)
                else ProjectToolPorts(tool)
            )
            owner = ports.lifecycle.basis.owner
            admission = owner.admission
            binding = index.get((str(admission.project_root), instance))
            if binding is None or binding[0] is not owner:
                raise ValueError(
                    "C218 port does not belong to the registered Project owner"
                )
            if ports.query is not None and ports.query.owner is not owner:
                raise ValueError(
                    "C221 port does not belong to the same Project owner"
                )
            self.tools[instance] = ports

    def port(self, path, headers):
        target = urlsplit(path)
        if target.path != "/":
            return None, 404
        owner = selected_owner(
            self.index, target.query, headers.get("authorization", "")
        )
        if owner is None:
            return None, 404
        port = self.tools.get(owner.admission.scope.instance_id)
        if port is None:
            return None, 404
        return (port, 200) if owner.readiness is not None else (None, 503)

    def catalog(self, path, headers):
        port, status = self.port(path, headers)
        if port is None:
            return status, error("catalog_unavailable")
        entries = tool_catalog()
        if port.query is not None:
            entries.append(port.query.catalog())
        return status, {"tools": entries}

    def invoke(self, path, headers, stream):
        exchange = None
        try:
            port, status = self.port(path, headers)
            if port is None:
                return status, error("route_unavailable")
            owner = port.lifecycle.basis.owner
            request = invocation(headers, stream)
            exchange = request["exchange_id"]
            if request["name"] == "query_run":
                if port.query is None:
                    return 503, error("route_unavailable", exchange)
                status, payload = port.query.invoke(
                    exchange, request["arguments"]
                )
                if (
                    status == 200
                    and payload.get("exchange_id") == exchange
                    and isinstance(payload.get("result"), dict)
                ):
                    payload = {
                        **payload,
                        "_selected_project": {
                            "root": str(owner.admission.project_root),
                            "instance": owner.admission.scope.instance_id,
                        },
                    }
                return status, payload
            result = port.lifecycle.invoke(
                request["name"], request["arguments"]
            )
            return 200, {"exchange_id": exchange, "result": result}
        except ValueError, TypeError:
            return 400, error("invalid_input", exchange)
        except Exception:  # noqa: BLE001 - terminal transport boundary, never replay the owner call
            return 500, error("outcome_unknown", exchange)
