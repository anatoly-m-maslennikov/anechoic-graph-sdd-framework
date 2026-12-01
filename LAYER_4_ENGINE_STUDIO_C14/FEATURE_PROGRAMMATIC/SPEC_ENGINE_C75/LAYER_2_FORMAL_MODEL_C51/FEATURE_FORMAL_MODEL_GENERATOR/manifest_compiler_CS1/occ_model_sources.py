"""Read active Occurrent Model Manifests without changing Continuant claims."""

import os
import re
from pathlib import Path

import tomllib
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared import (
    CEILINGS,
    ReadContext,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.content.carrier_read__pub import (
    parse_carrier,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.content.content__shared import (
    parse_content,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.header.header__shared import (
    CUSTOM_MODEL_DIRECTORY,
    PROJECT_CONFIG_DIRECTORY,
    native_header_view,
)
from markdown_it import MarkdownIt

_TEMPLATES = {"manifest_allowed_transitions", "manifest_transition_workflows"}


def _manifest(body, source):
    sections = [
        section
        for section in parse_content(body)
        if section["property_path"][:1] == ["formal_manifest"]
    ]
    if len(sections) != 1 or sections[0]["property_path"] != ["formal_manifest"]:
        raise ValueError(f"{source}: expected one Formal Manifest")
    markdown = sections[0]["direct_markdown"] or ""
    tokens = MarkdownIt("commonmark").parse(markdown)
    if (
        len(tokens) != 1
        or tokens[0].type != "fence"
        or tokens[0].info.strip() != "toml"
        or tokens[0].map is None
        or markdown.splitlines()[tokens[0].map[1] - 1].strip() != tokens[0].markup
    ):
        raise ValueError(f"{source}: expected one TOML fence")
    try:
        return tomllib.loads(tokens[0].content)
    except tomllib.TOMLDecodeError as error:
        raise ValueError(f"{source}: invalid TOML: {error}") from error


def read_occ_model_sources(control_root, component_root):
    """Return active source identities and TOML in one consistent read."""
    control = Path(os.path.abspath(control_root))
    component = Path(os.path.abspath(component_root))
    from .active_model_sources import _check_component_path

    _check_component_path(control, component)
    reader = ReadContext([str(control)], dict(CEILINGS))
    folders = [(component / "_DOM" / "OCC", False)]
    folders += [
        (control / name / CUSTOM_MODEL_DIRECTORY, True)
        for name in dict.fromkeys(
            (PROJECT_CONFIG_DIRECTORY, "__PROJECT_CONFIG", "002_PROJECT_CONFIG")
        )
    ]
    records, identifiers = [], set()
    for folder, custom in folders:
        if not folder.exists() and not folder.is_symlink():
            continue
        for path in sorted(reader.inventory_shallow(folder)):
            carrier = parse_carrier(reader.read(path), path)
            header = native_header_view(carrier.metadata)
            context, state = header.get("context"), header.get("state")
            if not isinstance(context, dict) or not isinstance(state, dict):
                continue
            if (
                state.get("status") != "active"
                or context.get("template") not in _TEMPLATES
            ):
                continue
            source = str(path.relative_to(control))
            identity = header.get("identity", {})
            identifier = identity.get("atom_id") if isinstance(identity, dict) else None
            version = state.get("version")
            if (
                context.get("lens") != "DOM/OCC"
                or context.get("container") != {"component": "C00" if custom else "C9"}
                or header.get("atom_family") != ("PROJECT_CONFIG" if custom else "SPEC")
                or not isinstance(identifier, str)
                or not re.fullmatch(
                    r"[A-Z]+-[CP]-[0-9]+" if custom else r"[A-Z]+-S-[0-9]+", identifier
                )
                or not path.name.startswith(identifier + "-")
                or type(version) is not int
                or version < 1
            ):
                raise ValueError(f"{source}: invalid Occurrent Model source")
            if identifier in identifiers:
                raise ValueError(f"{source}: duplicate Occurrent Model source ID")
            identifiers.add(identifier)
            records.append(
                (
                    f"{source}@{version}",
                    context["template"],
                    _manifest(carrier.body, source),
                )
            )
    if reader.currentness()["state"] != "unchanged":
        raise ValueError("Occurrent Model source inputs changed during selection")
    return records
