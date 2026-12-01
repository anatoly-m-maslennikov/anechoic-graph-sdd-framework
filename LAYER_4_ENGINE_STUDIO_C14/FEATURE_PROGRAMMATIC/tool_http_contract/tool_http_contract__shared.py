"""Current Tool HTTP wire contract shared by the transport and exporters."""

import copy
from typing import Any

from jsonschema import Draft202012Validator, SchemaError
from pydantic import BaseModel, ConfigDict, Field


TOOL_REST_PATH = "/"
_UNADAPTABLE_ROOT_KEYS = frozenset(
    {
        "$ref",
        "$dynamicRef",
        "allOf",
        "anyOf",
        "oneOf",
        "not",
        "if",
        "then",
        "else",
        "dependentRequired",
        "dependentSchemas",
        "enum",
        "const",
        "maxProperties",
        "patternProperties",
        "propertyNames",
        "unevaluatedProperties",
    }
)


class Invocation(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    name: str = Field(min_length=1)
    arguments: dict[str, Any] | None
    session_id: str | None
    public_base_url: str | None


def public_tool(tool: dict[str, Any]) -> dict[str, Any]:
    """Add the shared Project and caller-context arguments to a native Tool."""
    schema = copy.deepcopy(tool["inputSchema"])
    if not isinstance(schema, dict):
        raise ValueError("Native Tool input schema is invalid")
    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError as error:
        raise ValueError("Native Tool input schema is invalid") from error
    if _UNADAPTABLE_ROOT_KEYS.intersection(schema):
        raise ValueError(
            "Native Tool input schema cannot safely add project_root at its "
            "root"
        )
    if {"project_root", "caller_context"} & schema.get(
        "properties", {}
    ).keys():
        raise ValueError(
            "Native Tool cannot use a reserved MCP envelope field"
        )
    if schema.get("type") not in (None, "object"):
        raise ValueError("Native Tool input is not a root object")
    properties = dict(schema.get("properties", {}))
    properties["project_root"] = {"type": "string", "minLength": 1}
    properties["caller_context"] = {
        "type": "object",
        "properties": {
            "session_id": {"type": "string", "minLength": 1, "pattern": "\\S"}
        },
        "required": ["session_id"],
        "additionalProperties": False,
    }
    required_fields = list(schema.get("required", []))
    if "project_root" not in required_fields:
        required_fields.append("project_root")
    schema["type"], schema["properties"], schema["required"] = (
        "object",
        properties,
        required_fields,
    )
    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError as error:
        raise ValueError("Public Tool input schema is invalid") from error
    return {**tool, "inputSchema": schema}


def tool_failure(code, message):
    rejected = code in {"tool_input_invalid", "tool_unavailable"}
    diagnostic = (
        "Unknown Tool"
        if code == "tool_unavailable"
        else code
        if rejected
        else f"{code}: {message}"
    )
    return {
        "error": {
            "code": code,
            "message": message,
            "tool_result": {
                "outcome": "rejected" if rejected else "failed",
                "diagnostics": [diagnostic],
            },
        }
    }
