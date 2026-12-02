"""Export the Backend Tool API at image build time."""

import argparse
import json
import tomllib
from pathlib import Path

_TEXT = {"type": "string"}
_NULLABLE_TEXT = {"type": ["string", "null"]}
_INSTANCE = {"type": "string", "pattern": "^[a-f0-9]{64}$"}


def _object(properties):
    return {
        "type": "object",
        "properties": properties,
        "required": list(properties),
        "additionalProperties": False,
    }


def _content(schema, **media):
    return {"application/json": {"schema": schema, **media}}


def _invocation_schema(invocation):
    schema = invocation.model_json_schema()
    for field in ("session_id", "public_base_url"):
        schema["properties"][field]["pattern"] = r"\S"
    schema["properties"]["arguments"] = {
        "description": (
            "Shared mode requires project_root. Pinned mode accepts an omitted "
            "root or either admitted root. Null arguments are pinned-only."
        ),
        "type": ["object", "null"],
        "properties": {
            "project_root": {
                "type": "string",
                "minLength": 1,
                "pattern": r"\S",
            }
        },
    }
    return schema


def _invocation_responses():
    project = _object(
        {"prefix": _TEXT.copy(), "instance_id": _INSTANCE.copy()}
    )
    success = _object(
        {
            "result": _object(
                {"value": {"type": "object"}, "text": _NULLABLE_TEXT.copy()}
            ),
            "project": project,
        }
    )
    error = _object(
        {
            "code": _TEXT.copy(),
            "message": _TEXT.copy(),
            "scope": {"enum": ["project", "tool"]},
        }
    )
    error["properties"]["tool_result"] = {"type": ["object", "null"]}
    failure = _object(
        {"error": error, "project": {"anyOf": [project, {"type": "null"}]}}
    )
    return {
        "200": {
            "description": "Tool result or request failure.",
            "content": _content({"oneOf": [success, failure]}),
        },
        "503": {
            "description": "Backend or Workbench unavailable.",
            "content": _content(failure),
        },
    }


def _catalog_operation(tools):
    descriptor = {
        "type": "object",
        "properties": {
            "name": _TEXT.copy(),
            "description": _NULLABLE_TEXT.copy(),
            "inputSchema": {"type": "object"},
            "annotations": {"type": ["object", "null"]},
        },
        "required": ["name", "description", "inputSchema"],
    }
    entries = {"type": "array", "items": descriptor}
    catalog = _object({"result": _object({"tools": entries})})
    return {
        "operationId": "listTools",
        "responses": {
            "200": {
                "description": "Installed Tool descriptors.",
                "content": _content(
                    catalog, example={"result": {"tools": tools}}
                ),
            }
        },
    }


def _tool_operations(tools, invocation):
    operations = {
        "get": _catalog_operation(tools),
        "post": {
            "operationId": "invokeTool",
            "parameters": [
                {
                    "name": "X-Anechoic-Project-Instance",
                    "in": "header",
                    "schema": _INSTANCE.copy(),
                }
            ],
            "requestBody": {
                "required": True,
                "content": _content(_invocation_schema(invocation)),
            },
            "responses": _invocation_responses(),
        },
    }
    operations["get"]["description"] = (
        "The example is derived from the packaged registry. "
        "The shared catalog can vary with admitted Projects. In pinned "
        "mode project_root is optional."
    )
    responses = operations["post"]["responses"]
    failure_content = responses["503"]["content"]
    operations["get"]["responses"]["503"] = responses["503"]
    responses["400"] = {
        "description": "Pinned Tool rejected its arguments.",
        "content": failure_content,
    }
    responses["500"] = {
        "description": "Pinned Workbench operation failed.",
        "content": failure_content,
    }
    responses["403"] = {
        "description": "Request origin rejected.",
        "content": failure_content,
    }
    responses["502"] = {
        "description": "Project receipt mismatch.",
        "content": failure_content,
    }
    return operations


def export_openapi(version, registry):
    """Describe the Current API from its packaged Tool registry."""
    from FEATURE_PROGRAMMATIC.tool_http_contract.tool_http_contract__shared import (
        TOOL_REST_PATH,
        Invocation,
        public_tool,
    )

    names = set(registry["public_tools"])
    tools = [
        public_tool(tool)
        for provider in registry["providers"]
        for tool in provider["tools"]
        if tool["name"] in names
    ]
    if len(tools) != len(names):
        raise ValueError("Registry public Tools do not match descriptors")
    operations = _tool_operations(tools, Invocation)
    return {
        "openapi": "3.1.0",
        "info": {
            "title": "ANECHOIC Shared Backend Tool API",
            "version": version,
            "description": "The Backend checks Project admission at runtime. "
            "The advertised Tool catalog can vary by Project.",
        },
        "paths": {TOOL_REST_PATH: operations},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument(
        "--version-file", type=Path, default=Path("version.toml")
    )
    args = parser.parse_args()
    with args.version_file.open("rb") as version_file:
        version = tomllib.load(version_file)["framework"]["version"]
    registry = json.loads(args.registry.read_text())
    document = export_openapi(version, registry)
    print(json.dumps(document, indent=2, sort_keys=True))
