"""Adapt native Tool descriptors to the shared HTTP contract."""

from mcp import types

from FEATURE_PROGRAMMATIC.tool_http_contract.tool_http_contract__shared import (
    public_tool as http_tool,
)


def public_tool(tool: types.Tool, *, required: bool = True) -> types.Tool:
    value = http_tool(tool.model_dump(by_alias=True), required=required)
    return tool.model_copy(update={"input_schema": value["inputSchema"]})


__all__ = ["public_tool"]
