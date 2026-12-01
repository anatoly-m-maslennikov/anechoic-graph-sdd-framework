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
            if state.get("status") != "active":
                continue
            source = str(path.relative_to(control))
            if context.get("template") not in _TEMPLATES:
                if not custom or context.get("lens") == "DOM/OCC":
                    raise ValueError(f"{source}: unsupported Occurrent Model Template")
                continue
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


def split_occ_model_rows(rows):
    """Validate Occurrent rows from the pinned capture and separate Continuants."""
    from pathlib import PurePosixPath

    from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.model.model_ontology_path__pub import (
        ontology_component_path,
    )

    continuant, occurrent, seen_paths, seen_ids = [], [], set(), set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {
            "source_path",
            "exact_ref",
            "metadata",
            "body",
        }:
            raise ValueError("invalid Model source row fields")
        source = row["source_path"]
        if not isinstance(source, str):
            raise ValueError("invalid Model source path")
        path = PurePosixPath(source)
        component = ontology_component_path(path)
        is_occ = (
            component is not None
            and path.relative_to(component).parts[:-1] == ("_DOM", "OCC")
            and path.suffix == ".md"
        )
        header = native_header_view(row["metadata"])
        context, state = header.get("context"), header.get("state")
        template = context.get("template") if isinstance(context, dict) else None
        custom = (
            len(path.parts) == 3
            and path.parts[0]
            in {PROJECT_CONFIG_DIRECTORY, "__PROJECT_CONFIG", "002_PROJECT_CONFIG"}
            and path.parts[1] == CUSTOM_MODEL_DIRECTORY
        )
        if not is_occ and not (custom and template in _TEMPLATES):
            continuant.append(row)
            continue
        if source in seen_paths:
            raise ValueError(f"{source}: duplicate Occurrent source path")
        seen_paths.add(source)
        if not isinstance(state, dict) or state.get("status") != "active":
            continue
        if template not in _TEMPLATES:
            raise ValueError(f"{source}: unsupported Occurrent Model Template")
        identity = header.get("identity", {})
        identifier = identity.get("atom_id") if isinstance(identity, dict) else None
        version = state.get("version")
        if (
            path.is_absolute()
            or str(path) != source
            or ".." in path.parts
            or "\\" in source
            or context.get("lens") != "DOM/OCC"
            or context.get("container") != {"component": "C00" if custom else "C9"}
            or header.get("atom_family") != ("PROJECT_CONFIG" if custom else "SPEC")
            or not isinstance(identifier, str)
            or not re.fullmatch(
                r"[A-Z]+-[CP]-[0-9]+" if custom else r"[A-Z]+-S-[0-9]+", identifier
            )
            or not path.name.startswith(identifier + "-")
            or type(version) is not int
            or version < 1
            or row["exact_ref"] != f"{identifier}@{version}"
            or not isinstance(row["body"], str)
        ):
            raise ValueError(f"{source}: invalid Occurrent Model source")
        if identifier in seen_ids:
            raise ValueError(f"{source}: duplicate Occurrent Model source ID")
        seen_ids.add(identifier)
        occurrent.append(
            (f"{source}@{version}", template, _manifest(row["body"], source))
        )
    return continuant, occurrent
