"""Translate Studio MCP tool requests without owning Project data or effects."""

import json
from uuid import uuid4

import httpx
from mcp import types
from mcp.shared.exceptions import MCPError

LIFECYCLE_NAMES = {
    "atom_lifecycle_create_update_atom",
    "atom_lifecycle_change_atom_status",
}
RELEASE_NAMES = LIFECYCLE_NAMES | {"query_run"}


class DecisionToolsHttp:
    def __init__(self, backend):
        self.url = backend.base + "/"

    async def forward(self, context, *, body=None):
        request = context.request
        if request is None or not request.url.query:
            raise MCPError(
                types.INVALID_PARAMS, "Expected explicit Project selection"
            )
        headers = {"Authorization": request.headers.get("authorization", "")}
        async with httpx.AsyncClient(trust_env=False, timeout=None) as client:
            try:
                reply = await client.request(
                    "GET" if body is None else "POST",
                    self.url,
                    params=request.url.query,
                    headers=headers,
                    json=body,
                )
                return reply.status_code, reply.json()
            except httpx.RequestError, ValueError:
                return 502, {
                    "error": "outcome_unknown"
                    if body
                    else "catalog_unavailable"
                }

    async def list_tools(self, context, _params):
        status, payload = await self.forward(context)
        rows = payload.get("tools") if isinstance(payload, dict) else None
        if (
            status != 200
            or not isinstance(rows, list)
            or len(rows) not in (len(LIFECYCLE_NAMES), len(RELEASE_NAMES))
        ):
            raise MCPError(
                types.INTERNAL_ERROR, "Studio tool catalog unavailable"
            )
        try:
            tools = [types.Tool.model_validate(tool) for tool in rows]
        except ValueError as error:
            raise MCPError(
                types.INTERNAL_ERROR, "Invalid Studio tool catalog"
            ) from error
        expected = (
            RELEASE_NAMES
            if len(tools) == len(RELEASE_NAMES)
            else LIFECYCLE_NAMES
        )
        if {tool.name for tool in tools} != expected:
            raise MCPError(types.INTERNAL_ERROR, "Invalid Studio tool names")
        return types.ListToolsResult(tools=tools)

    async def call_tool(self, context, params):
        if params.name not in RELEASE_NAMES:
            raise MCPError(types.INVALID_PARAMS, "Unknown Studio tool")
        exchange = uuid4().hex
        status, payload = await self.forward(
            context,
            body={
                "name": params.name,
                "arguments": params.arguments or {},
                "exchange_id": exchange,
            },
        )
        if not isinstance(payload, dict):
            return tool_reply({"error": "outcome_unknown"}, failed=True)
        if (
            status == 200
            and payload.get("exchange_id") == exchange
            and isinstance(payload.get("result"), dict)
        ):
            return tool_reply(payload["result"])
        if payload.get("exchange_id") != exchange:
            payload = {
                "error": "route_unavailable"
                if status in (404, 503)
                else "outcome_unknown"
            }
        return tool_reply(payload, failed=True)


def tool_reply(payload, *, failed=False):
    return types.CallToolResult(
        is_error=failed,
        structured_content=payload,
        content=[types.TextContent(type="text", text=json.dumps(payload))],
    )
