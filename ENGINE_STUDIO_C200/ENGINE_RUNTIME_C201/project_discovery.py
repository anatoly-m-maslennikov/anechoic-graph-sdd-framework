"""Select Studio Projects from trusted startup settings before opening any DB."""

import json
from contextlib import ExitStack, contextmanager
from pathlib import Path
from secrets import token_urlsafe
from uuid import uuid4

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

from ENGINE_STUDIO_C200.LIBRARIES.FILE_ADAPTER_C210 import ReadContext
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.content.carrier_read__pub import (
    parse_carrier,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.settings_carrier__pub import (
    parse_settings_carrier,
)

from ._staging_binding import (
    canonical_directory,
    identifier,
    verify_project_declaration,
)
from .foreground_projection import foreground_start_failure
from .service_children import start_services
from .startup_diagnostics import startup_step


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


def check_bindings(selections, owners):
    admissions = [owner.admission for owner in owners]
    for selected, admission in zip(selections, admissions, strict=True):
        if (
            admission.project_root,
            admission.control_root,
            admission.project_declaration,
        ) != (selected.root, selected.control, selected.declaration):
            raise ValueError(
                "Issued Runtime admission does not match the discovered Project"
            )
    for key in ("database_path", "socket_path", "server_instance"):
        if len({getattr(admission, key) for admission in admissions}) != len(
            admissions
        ):
            raise ValueError(
                "Enabled Projects require distinct native bindings"
            )
    if len({admission.scope.instance_id for admission in admissions}) != len(
        admissions
    ):
        raise ValueError("Enabled Projects require distinct instances")


@contextmanager
def start_enabled_projects(
    settings_file, admit, *, mcp_host="127.0.0.1", mcp_port=0, bind_tools=None
):
    """The trusted admit port supplies issued authority, not discovery input."""
    run_id = uuid4().hex
    with startup_step("discover_projects", run_id):
        selections = tuple(
            declaration_selection(root)
            for root in enabled_roots(settings_file)
        )
    with startup_step("admit_projects", run_id):
        owners = tuple(admit(selected) for selected in selections)
        check_bindings(selections, owners)
    if not owners:
        yield (), (), None
        return
    with ExitStack() as stack:
        tools = {}
        for ordinal, (selected, owner) in enumerate(
            zip(selections, owners, strict=True), 1
        ):
            stack.callback(owner.stop)
            with startup_step(
                "start_project",
                run_id,
                project_prefix=selected.prefix,
                project_ordinal=ordinal,
            ):
                started = owner.start_with_projection("fresh", "startup", "g1")
                if failure := foreground_start_failure(
                    started, ready=owner.readiness is not None
                ):
                    raise RuntimeError(
                        f"Enabled Project startup did not confirm readiness: {failure}"
                    )
                if (
                    bind_tools is not None
                    and (port := bind_tools(owner)) is not None
                ):
                    tools[owner.admission.scope.instance_id] = port
        with startup_step("start_shared_services", run_id):
            bindings = tuple((owner, token_urlsafe(32)) for owner in owners)
            children = stack.enter_context(
                start_services(
                    owners[0],
                    project_bindings=bindings,
                    mcp_host=mcp_host,
                    mcp_port=mcp_port,
                    tools=tools,
                )
            )
        yield owners, bindings, children
