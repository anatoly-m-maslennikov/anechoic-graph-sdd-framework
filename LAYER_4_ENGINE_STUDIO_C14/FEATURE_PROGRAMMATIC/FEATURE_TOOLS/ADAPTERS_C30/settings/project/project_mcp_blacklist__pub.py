"""Validate the MCP tool blacklist in Project settings."""

from collections.abc import Mapping


class _SchemaError(ValueError):
    def __init__(self, field: str, message: str):
        self.field = field
        super().__init__(message)


def _string(value, field: str) -> str:
    if type(value) is not str or not value:
        raise _SchemaError(field, "An exact nonempty string is required.")
    return value


def mcp_tool_blacklist(settings: Mapping[str, object]) -> frozenset[str]:
    "Read exact disabled MCP names from validated or frozen Settings values."
    mcp = settings.get("project_mcp", {})
    if not isinstance(mcp, Mapping):
        raise _SchemaError("project_mcp", "A Settings table is required.")
    names = mcp.get("tool_blacklist", ())
    if type(names) not in (list, tuple):
        raise _SchemaError(
            "project_mcp.tool_blacklist",
            "An array of exact nonempty strings is required.",
        )
    return frozenset(
        _string(name, "project_mcp.tool_blacklist") for name in names
    )
