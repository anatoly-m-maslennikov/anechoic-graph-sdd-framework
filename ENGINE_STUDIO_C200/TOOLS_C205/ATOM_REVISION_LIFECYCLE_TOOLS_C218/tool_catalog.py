"""Stage 1 metadata for the two admitted lifecycle tools."""

from .decision_requests import CHANGE_STATUS, CREATE_UPDATE


def tool_catalog():
    return [
        {
            "name": CREATE_UPDATE,
            "description": "Create, revise, copy, or edit a Specification Draft under the selected Project Model.",
            "inputSchema": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "atom_id": {"type": ["string", "null"]},
                    "copy": {"type": "boolean"},
                    "edit": {"type": "boolean"},
                    "expected_updated_at": {"type": ["string", "null"]},
                    "remove_relations": {"type": "null"},
                    "header": {"type": ["object", "null"]},
                    "summary": {"type": ["string", "null"]},
                    "content": {"type": ["string", "null"]},
                },
            },
        },
        {
            "name": CHANGE_STATUS,
            "description": "Move an exact Specification Draft to Ready under the selected Project Model.",
            "inputSchema": {
                "type": "object",
                "additionalProperties": False,
                "required": ["atom_id", "version", "target_status"],
                "properties": {
                    "atom_id": {"type": "string"},
                    "version": {"type": "integer", "minimum": 1},
                    "target_status": {"const": "ready"},
                },
            },
        },
    ]
