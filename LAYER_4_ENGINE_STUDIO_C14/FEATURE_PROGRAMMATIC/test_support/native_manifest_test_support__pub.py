"""Validated native Manifest input shared by selection and MCP tests."""

from dataclasses import field

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass


@dataclass(
    config=ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)
)
class ProjectManifest:
    atom_id: str
    ref_id: str
    version: int
    tier: int
    name: str
    prefix: str
    parameters: dict[str, object] = field(default_factory=dict)
    viewpoint_whitelist: list[str] | None = None


def validate_manifest(fields, component_id):
    if component_id != "C0":
        raise ValueError("Manifest must be contained by the Project")
    manifest = ProjectManifest(**fields)
    if manifest.tier != -1:
        raise ValueError("tier: value must be one of -1")
    return manifest
