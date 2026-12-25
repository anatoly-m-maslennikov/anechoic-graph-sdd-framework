"""Select Studio Projects from trusted startup settings before opening any DB."""

import json
from pathlib import Path

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

from ENGINE_STUDIO_C200.LIBRARIES._carrier_read import parse_carrier
from ENGINE_STUDIO_C200.LIBRARIES._settings_carrier import (
    parse_settings_carrier,
)
from ENGINE_STUDIO_C200.LIBRARIES.FILE_ADAPTER_C210.file_adapter__shared import (
    ReadContext,
)

from ._staging_binding import (
    canonical_directory,
    identifier,
    verify_project_declaration,
)


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class ProjectSelection:
    root: Path
    control: Path
    declaration: Path
    identity: str
    prefix: str


def guarded_read(reader, path):
    raw = reader.read(path)
    if raw is None:
        raise ValueError("Missing startup carrier bytes")
    return raw


def enabled_roots(settings_file):
    if (
        settings_file.is_symlink()
        or settings_file.resolve(strict=True) != settings_file
        or not settings_file.is_file()
    ):
        raise ValueError(
            "Expected an explicit canonical Global Runtime settings file"
        )
    reader = ReadContext(roots=[str(settings_file.parent)], limits={})
    document = parse_settings_carrier(guarded_read(reader, settings_file))
    roots = document.get("enabled_projects")
    if not isinstance(roots, list) or not all(
        isinstance(root, str) for root in roots
    ):
        raise ValueError("Expected the Studio enabled_projects string array")
    return tuple(Path(root) for root in dict.fromkeys(roots))


def literal_settings(body):
    section = (
        body.partition("\n## Formal Identity\n")[2]
        .split("\n## ", 1)[0]
        .strip()
    )
    opening = "```lean\nimport Lean\n\nopen Lean\n\ndef projectIdentity : Lean.Json := json% "
    delimiter = "\n\ndef projectStartupSettings : Lean.Json := json% "
    if not section.startswith(opening) or not section.endswith("\n```"):
        raise ValueError(
            "Expected literal Project Identity and startup settings"
        )
    identity, separator, settings = section[len(opening) : -4].partition(
        delimiter
    )
    if not separator:
        raise ValueError("Missing Project startup settings")
    try:
        return json.loads(identity), json.loads(settings)
    except ValueError as error:
        raise ValueError(
            "Invalid literal Project Identity or startup settings"
        ) from error


def declaration_selection(root):
    if not canonical_directory(root):
        raise ValueError("Enabled Project root must be a canonical directory")
    reader = ReadContext(roots=[str(root)], limits={})
    candidates = [
        path
        for path in reader.inventory_shallow(root)
        if path.suffix == ".md" and "-PROJECT_DECLARATION--" in path.name
    ]
    if len(candidates) != 1:
        raise ValueError(
            "Enabled Project requires exactly one root Project Declaration"
        )
    (path,) = candidates
    if path.is_symlink() or not path.is_file():
        raise ValueError("Expected a regular root Project Declaration")
    carrier = parse_carrier(guarded_read(reader, path), path)
    body, header = carrier.body, carrier.metadata
    if (
        header.get("atom_family") != "SPEC"
        or header.get("context", {}).get("template") != "project_declaration"
        or header.get("state", {}).get("status") != "active"
    ):
        raise ValueError("Expected an Active Project Declaration")
    identity, settings = literal_settings(body)
    try:
        key, name, prefix = (
            identity["id"],
            identity["name"],
            settings["prefix"],
        )
        mark = {"underscore": "_", "dot": "."}[
            settings["parameters"]["root"]["prefix"]
        ]
        if name != settings["name"] or not all(
            identifier(v) for v in (key, name, prefix)
        ):
            raise ValueError(
                "Incoherent Project Identity and startup settings"
            )
    except (KeyError, TypeError) as error:
        raise ValueError("Missing Project startup fields") from error
    control = root / (mark + "anechoic_" + name.casefold())
    if not canonical_directory(control):
        raise ValueError("Expected the declared Project control directory")
    verify_project_declaration(root, control, path)
    return ProjectSelection(root, control, path, key, prefix)


def discover_enabled_projects(settings_file):
    """Read C210 settings and literal declarations into trusted selections."""
    return tuple(
        declaration_selection(root) for root in enabled_roots(settings_file)
    )
