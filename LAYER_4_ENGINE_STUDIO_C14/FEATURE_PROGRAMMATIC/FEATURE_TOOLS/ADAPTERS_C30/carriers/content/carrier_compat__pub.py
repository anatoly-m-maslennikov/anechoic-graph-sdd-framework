"""Temporary compatibility exports for legacy carrier-header tooling."""

from ENGINE_STUDIO_C200.LIBRARIES._carrier_compat import (
    GROUP_FIELDS,
    GROUP_ORDER,
    ROLE_FIELDS,
    canonical_role_name,
    carrier_read_view,
    equal_values,
    header_field_paths,
    header_path,
    header_value,
    is_current_requirement_declaration,
    is_logical_container,
    matches_carrier_label,
    path_value,
    project_root_container_view,
)

__all__ = [
    "GROUP_FIELDS",
    "GROUP_ORDER",
    "ROLE_FIELDS",
    "canonical_role_name",
    "carrier_read_view",
    "equal_values",
    "header_field_paths",
    "header_path",
    "header_value",
    "is_current_requirement_declaration",
    "is_logical_container",
    "matches_carrier_label",
    "path_value",
    "project_root_container_view",
]
