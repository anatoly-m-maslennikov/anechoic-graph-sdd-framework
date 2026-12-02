"""Read and validate inputs to an explicit legacy Project selection."""

from pathlib import Path
from typing import Any

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import (
        ProjectSelectionError,
        ReadContext,
        ScopeUnitDeclarations,
        read_scope_unit_declarations,
        read_settings_carrier,
    )  # fmt: skip
from .project_selection_paths import _control_relative


def _read_toml(reader: ReadContext, path: Path) -> dict[str, Any]:
    try:
        return read_settings_carrier(path, read_bytes=reader.read)
    except (OSError, RuntimeError, UnicodeError, ValueError) as error:
        raise ProjectSelectionError(
            f"Required Project carrier is unavailable or invalid: {path.name}"
        ) from error


def _validate_settings(settings: dict[str, Any], relative: Path) -> str:
    paths = settings.get("paths")
    if not isinstance(paths, dict):
        raise ProjectSelectionError(
            "Project Settings must contain a paths table"
        )
    declared = paths.get("control_root")
    if (
        not isinstance(declared, str)
        or _control_relative(declared) != relative
    ):
        raise ProjectSelectionError(
            "Project Settings control_root contradicts the selection"
        )
    project = settings.get("project")
    if (
        not isinstance(project, dict)
        or not isinstance(project.get("name"), str)
        or not project["name"].strip()
    ):
        raise ProjectSelectionError(
            "Project Settings must contain a non-empty Project name"
        )
    return project["name"]


def _selected_declarations(
    root: Path,
    relative: Path,
    control: Path,
    reader: ReadContext,
    indexed_declarations: ScopeUnitDeclarations | None,
    project_name: str,
) -> ScopeUnitDeclarations:
    declarations = indexed_declarations
    if declarations is None:
        declarations = read_scope_unit_declarations(
            root, relative, reader=reader
        )
    elif (
        not isinstance(declarations, ScopeUnitDeclarations)
        or not declarations.paths
        or any(
            not path.is_absolute() or not path.is_relative_to(control)
            for path in declarations.paths
        )
    ):
        raise ProjectSelectionError(
            "Indexed declarations belong to another Project"
        )
    if declarations.root.name != project_name:
        raise ProjectSelectionError(
            "Project root declaration contradicts Project Settings name"
        )
    return declarations


def _selection_provenance(
    root: Path,
    settings_path: Path,
    settings: dict[str, Any],
    reader: ReadContext,
    declarations: ScopeUnitDeclarations,
) -> dict[str, Any]:
    provenance = {
        path.relative_to(root).as_posix(): {
            "sha256": reader.fingerprints[str(path)],
            "size": reader.sizes[str(path)],
            "schema_version": document.get("schema_version"),
        }
        for path, document in ((settings_path, settings),)
    }
    provenance.update(
        {path: dict(pin) for path, pin in declarations.source_pins.items()}
    )
    return provenance
