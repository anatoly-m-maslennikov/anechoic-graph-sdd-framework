"""Build Static-only C30 inputs from pinned C214 inputs, not a published graph.

The carrier input is a checkout-relative pathname-to-SHA-256 JSON map. The
checkout must contain a version-1 declaration with ordered ``python_roots``
and ``components`` keyed by C214 ID. Each record declares its realized ``path``
and, unless literal Access already exists, the Studio Component's ``code``
policy. New policy uses closed exact ``imports.only`` and exact ``exports``;
nonempty exports can name only marked entrypoints and specific consumers.
This file is never loaded by Runtime, and typed Runtime Access is not policy
input for the Static gate.
"""

import json
import os
import re
import sys
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path, PurePosixPath

from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.project_discovery import (
    literal_settings,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.PROJECT_STRUCTURE_C214.regular_structure import (
    identity_row,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.PROJECT_STRUCTURE_C214.structure_engine__shared import (
    compile_structure,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.content.carrier_read__pub import (
    parse_carrier,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.project_realization_options import (
    realization_options,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.structure.code_access_rules__pub import (
    parse_code_access,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.structure.structure__shared import (
    parse_structure,
    realization_component_paths,
)

STUDIO_PATH = "ENGINE_STUDIO_C200"
_MARKERS = {
    "PROJECT_DECLARATION": "project_declaration",
    "COMPONENT_DECLARATION": "component_declaration",
    "DECLARED_PACKAGE": "declared_package",
    "IMPORT_MANIFEST": "import_declaration",
    "IMPORT_DECLARATION": "import_declaration",
    "COMPONENT_SEED_DECLARATION": "component_seed_declaration",
    "COMPONENT_SEED": "component_seed_declaration",
}
_FILENAME = re.compile(r"-(" + "|".join(_MARKERS) + r")--")
_DIGEST = re.compile(r"[0-9a-f]{64}")
_SELECTOR = re.compile(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*", re.ASCII)
_COMPONENT = re.compile(r"C[0-9]+")


@dataclass(frozen=True)
class Carrier:
    path: str
    ref: str
    digest: str
    template: str
    parent: str | None
    body: str

    def section(self, name):
        parts = self.body.split(f"\n## {name}\n")
        if len(parts) > 2:
            raise ValueError(f"Repeated {name} in {self.path}")
        return (
            parts[1].split("\n## ", 1)[0].strip() if len(parts) == 2 else None
        )

    def row(self):
        row = identity_row(
            {
                "source": self.path,
                "template": self.template,
                "carrier_parent": self.parent,
                "formal_identity": self.section("Formal Identity"),
                "formal_endpoints": self.section("Formal Endpoints"),
            }
        )
        if self.template != "project_declaration":
            row["carrier_parent"] = self.parent
        return row

    def record(self):
        return {"ref": self.ref, "sha256": self.digest}


def _json(raw):
    def unique(pairs):
        result = dict(pairs)
        if len(pairs) != len(result):
            raise ValueError("Duplicate JSON key in Studio boundary inputs")
        return result

    try:
        return json.loads(raw, object_pairs_hook=unique)
    except (json.JSONDecodeError, UnicodeError) as error:
        raise ValueError("Invalid JSON Studio boundary input") from error


def _sha(raw):
    return sha256(raw).hexdigest()


def _local(root, relative, *, directory=False):
    if not isinstance(relative, str) or not relative or "\\" in relative:
        raise ValueError("Expected a canonical checkout-relative path")
    path = PurePosixPath(relative)
    if path.is_absolute() or ".." in path.parts or relative != path.as_posix():
        raise ValueError(
            f"Expected a canonical checkout-relative path: {relative}"
        )
    full = root / path
    if full.resolve(strict=True) != full or not (
        full.is_dir() if directory else full.is_file()
    ):
        raise ValueError(f"Invalid Studio boundary input path: {relative}")
    return full


def _carrier(root, path, template):
    relative = path.relative_to(root).as_posix()
    raw = _local(root, relative).read_bytes()
    parsed = parse_carrier(raw, path)
    header = parsed.metadata
    state = header.get("state", {})
    if state.get("status") != "active":
        return None
    identity, version = header.get("atom_id"), state.get("version")
    authored_template = header.get("context", {}).get("template")
    if authored_template == "import_manifest":
        authored_template = "import_declaration"
    if (
        header.get("atom_family") != "SPEC"
        or authored_template != template
        or not isinstance(identity, str)
        or not identity
        or type(version) is not int
        or version < 1
    ):
        raise ValueError(f"Invalid Active {template} header: {relative}")
    parent = header.get("container", {}).get("component")
    return Carrier(
        relative,
        f"{identity}@{version}",
        _sha(raw),
        template,
        parent,
        parsed.body,
    )


def _paths(control):
    def propagate(error):
        raise error

    for folder, dirs, files in os.walk(control, onerror=propagate):
        dirs.sort()
        for name in sorted(files):
            if name.endswith(".md") and (match := _FILENAME.search(name)):
                yield Path(folder) / name, _MARKERS[match[1]]


def _capture_inventory(root):
    projects = [
        carrier
        for path in sorted(root.glob("*-PROJECT_DECLARATION--*.md"))
        if (carrier := _carrier(root, path, "project_declaration")) is not None
    ]
    if len(projects) != 1:
        raise ValueError(
            "Studio boundary needs exactly one Active root Project Declaration"
        )
    project = projects[0]
    identity, settings = literal_settings(project.body)
    parameters = settings.get("parameters", {})
    name = identity.get("name")
    marker = {"underscore": "_", "dot": "."}.get(
        parameters.get("root", {}).get("prefix")
    )
    if (
        identity.get("id") != "C00"
        or not isinstance(name, str)
        or not name.isidentifier()
        or name != settings.get("name")
        or not marker
    ):
        raise ValueError("Invalid Studio Project identity or control root")
    control = _local(
        root, f"{marker}anechoic_{name.casefold()}", directory=True
    )
    carriers = {project.path: project}
    for path, template in _paths(control):
        carrier = _carrier(root, path, template)
        if carrier is not None:
            carriers[carrier.path] = carrier
    if len({c.ref.split("@")[0] for c in carriers.values()}) != len(carriers):
        raise ValueError("Duplicate Active C214 carrier identity")
    if any(
        c.template == "component_seed_declaration" for c in carriers.values()
    ):
        raise ValueError(
            "Active Component Seed needs a C30 seed projection; not a C214 Endpoint"
        )
    return control, project, parameters, carriers


def capture_carrier_digests(root):
    """Pin the complete Active C214 carrier inventory in a frozen checkout."""
    *_, carriers = _capture_inventory(root)
    return {path: carrier.digest for path, carrier in carriers.items()}


def _inventory(root, pinned):
    if (
        not isinstance(pinned, dict)
        or not pinned
        or any(
            not isinstance(digest, str) or not _DIGEST.fullmatch(digest)
            for digest in pinned.values()
        )
    ):
        raise ValueError(
            "Expected pinned checkout-relative carrier SHA-256 map"
        )
    captured = _capture_inventory(root)
    actual = {path: carrier.digest for path, carrier in captured[3].items()}
    if actual != pinned:
        drift = sorted(
            path
            for path in actual.keys() | pinned.keys()
            if actual.get(path) != pinned.get(path)
        )
        raise ValueError(
            f"Frozen C214 carrier inventory differs: {', '.join(drift)}"
        )
    return captured


def _literal(section, opening):
    if (
        section is None
        or not section.startswith(opening)
        or not section.endswith("\n```")
    ):
        return None
    return _json(section[len(opening) : -4])


def _component_fields(cid, compiled, carrier):
    fields = {"name": compiled["name"]}
    section = carrier.section("Formal Identity")
    _, separator, placement_body = section.partition(
        "\n\ndef componentPlacement : Lean.Json := json% "
    )
    placement = (
        _json(placement_body.removesuffix("\n```")) if separator else None
    )
    if placement is not None:
        if not isinstance(placement, dict) or (
            placement.get("component_id"),
            placement.get("name"),
        ) != (cid, fields["name"]):
            raise ValueError(
                f"Component placement identity differs: {carrier.path}"
            )
        for key in ("layer", "viewpoint_whitelist"):
            fields[key] = placement[key]
    elif section.startswith("```lean\nimport StudioComponentIdentity\n"):
        layer = re.search(
            r"^  layer := (none|some [0-9]+)$", section, re.MULTILINE
        )
        viewpoints = re.search(
            r"^  viewpoint_whitelist := (\[[^\n]*\])$", section, re.MULTILINE
        )
        if layer is None or viewpoints is None:
            raise ValueError(
                f"Missing typed Component placement: {carrier.path}"
            )
        fields["layer"] = None if layer[1] == "none" else int(layer[1][5:])
        fields["viewpoint_whitelist"] = _json(viewpoints[1])
    else:
        raise ValueError(
            f"Missing literal Component placement: {carrier.path}"
        )
    if (
        (
            fields["layer"] is not None
            and (type(fields["layer"]) is not int or fields["layer"] < 0)
        )
        or not isinstance(fields["viewpoint_whitelist"], list)
        or any(
            not isinstance(flag, str) for flag in fields["viewpoint_whitelist"]
        )
    ):
        raise ValueError(f"Invalid Component placement: {carrier.path}")
    if carrier.section("Component Boundaries") or carrier.section(
        "Formal Boundaries"
    ):
        raise ValueError(
            f"Unsupported existing boundaries in Studio Structure: {carrier.path}"
        )
    access = _literal(
        carrier.section("Formal Access"),
        "```lean\ndef access : Lean.Json := json% ",
    )
    if access is not None:
        parse_code_access(access)
        fields["boundaries"] = access
    return fields


def _exact_selector(value):
    return (
        isinstance(value, str)
        and _SELECTOR.fullmatch(value)
        and value not in {"parent", "siblings"}
        and not _COMPONENT.fullmatch(value)
    )


def _static_code(code, cid, components):
    if not isinstance(code, dict) or set(code) - {
        "imports",
        "exports",
        "peer_access",
    }:
        raise ValueError(f"Invalid Static-only code policy: {cid}")
    imports, exports = code.get("imports"), code.get("exports")
    if (
        not isinstance(imports, dict)
        or set(imports) != {"only"}
        or not isinstance(imports["only"], list)
        or not all(map(_exact_selector, imports["only"]))
        or not isinstance(exports, dict)
    ):
        raise ValueError(
            f"Static-only {cid} policy needs exact imports.only and exports"
        )
    for name, rule in exports.items():
        # C61's shared/public modes grant visibility beyond the named list.
        if (
            not _exact_selector(name)
            or not any(
                part.endswith(("__shared", "__public"))
                for part in name.split(".")[-2:]
            )
            or any(part.startswith("_") for part in name.split("."))
            or not isinstance(rule, dict)
            or set(rule) != {"private"}
        ):
            raise ValueError(
                f"Static-only {cid} exports need an explicit entry and exact consumers"
            )
        consumers = rule["private"]
        if (
            not isinstance(consumers, list)
            or not consumers
            or any(
                not isinstance(consumer, str) or consumer not in components
                for consumer in consumers
            )
        ):
            raise ValueError(
                f"Static-only {cid} export needs known Component consumers"
            )
    parse_code_access({"code": code})
    return code


def _config(root, parameters, declarations):
    if (
        not isinstance(declarations, dict)
        or set(declarations) != {"version", "python_roots", "components"}
        or type(declarations["version"]) is not int
        or declarations["version"] != 1
        or not isinstance(declarations["components"], dict)
    ):
        raise ValueError(
            "Invalid Studio Static declarations schema (expected version 1)"
        )
    runtime = parameters.get("runtime", {})
    authored = runtime.get("iwe_console", runtime.get("workbench", {}))
    config = authored.get("import_graph", {})
    if not isinstance(config, dict):
        raise ValueError("Studio Static requires enabled import graph options")
    roots = declarations["python_roots"]
    if (
        not isinstance(roots, list)
        or not all(isinstance(path, str) for path in roots)
        or "." not in roots
        or len(set(roots)) != len(roots)
    ):
        raise ValueError(
            "Studio Static needs explicit Python roots, including the checkout root"
        )
    for path in roots:
        _local(root, path, directory=True)
    if "python_roots" in config and config["python_roots"] != roots:
        raise ValueError(
            "Studio Static Python roots conflict with authored Project options"
        )
    config = {**config, "python_roots": roots}
    realization_options(root, {"import_graph": config})
    return config


def _studio_scope(components):
    if "C200" not in components or components["C200"]["parent"] != "C00":
        raise ValueError("C214 did not establish C200 as a root Component")
    scope = {"C200"}
    while True:
        descendants = {
            cid for cid, item in components.items() if item["parent"] in scope
        }
        if descendants <= scope:
            return scope
        scope.update(descendants)


def _add_static_code(cid, components, policy, required):
    fields = components[cid]["fields"]
    if "code" in policy:
        boundaries = fields.setdefault("boundaries", {})
        if "code" in boundaries:
            raise ValueError(f"Cannot replace authored Code Access for {cid}")
        boundaries["code"] = _static_code(policy["code"], cid, components)
    if required and not (fields.get("boundaries") or {}).get("code"):
        raise ValueError(f"Missing authored Static-only Code Access for {cid}")


def _apply_declarations(root, components, declarations):
    scope = _studio_scope(components)
    policy_owners = {
        cid
        for cid, item in components.items()
        if "code" in item["fields"].get("boundaries", {})
    }
    if missing := (scope | policy_owners) - declarations.keys():
        raise ValueError(
            f"Missing Studio Static declarations: {', '.join(sorted(missing))}"
        )
    if declarations.keys() - components.keys():
        raise ValueError("Studio Static declarations name unknown Components")
    bindings = {}
    for cid, policy in sorted(declarations.items()):
        if not isinstance(policy, dict) or set(policy) not in (
            {"path"},
            {"path", "code"},
        ):
            raise ValueError(
                f"Invalid Studio Static Component declaration: {cid}"
            )
        relative = policy["path"]
        if isinstance(relative, str) and (root / relative).is_file():
            raise ValueError(
                f"C30 cannot represent file-owned Component {cid}: {relative}"
            )
        path = _local(root, relative, directory=True).relative_to(root)
        if (cid in scope) != path.is_relative_to(STUDIO_PATH) or (
            cid == "C200" and path.as_posix() != STUDIO_PATH
        ):
            raise ValueError(
                f"Studio Static Component path is out of scope: {cid} {path}"
            )
        _add_static_code(cid, components, policy, cid in scope)
        if path.as_posix() in bindings:
            raise ValueError(
                f"Duplicated Studio Static Component realization: {path}"
            )
        bindings[path.as_posix()] = cid
    return bindings


def prepare(root, model_path, model_digest, carrier_path, declaration_path):
    """Compile the pinned Active declarations and validate the resulting C30 input."""
    model_bytes = model_path.read_bytes()
    if (
        not _DIGEST.fullmatch(model_digest)
        or _sha(model_bytes) != model_digest
    ):
        raise ValueError(
            "Studio Static Model SHA-256 differs from the admitted input"
        )
    control, root_carrier, parameters, carriers = _inventory(
        root, _json(carrier_path.read_bytes())
    )
    model = _json(model_bytes)
    if not isinstance(model, dict) or "canonical_model_schema" not in model:
        raise ValueError(
            "Studio Static requires an admitted canonical C213 Model"
        )
    project, compiled, endpoints, warnings = compile_structure(
        model, [carrier.row() for carrier in carriers.values()]
    )
    if (
        project is None
        or project.get("source") != root_carrier.path
        or warnings
    ):
        raise ValueError(f"C214 refused Studio Static Structure: {warnings}")
    components = {}
    for cid, identity in sorted(compiled.items()):
        carrier = carriers[identity["source"]]
        components[cid] = {
            **carrier.record(),
            "parent": identity["parent"],
            "fields": _component_fields(cid, identity, carrier),
            "source_path": (root / carrier.path)
            .relative_to(control)
            .as_posix(),
        }
    # A policy must be authored in the checkout, not supplied by a caller elsewhere.
    relative = declaration_path.absolute().relative_to(root).as_posix()
    policy_bytes = _local(root, relative).read_bytes()
    policy = _json(policy_bytes)
    config = _config(root, parameters, policy)
    bindings = _apply_declarations(root, components, policy["components"])
    layout = (
        {"project": {"folder_layout": parameters["folder_layout"]}}
        if "folder_layout" in parameters
        else {}
    )
    structure = {
        "model_sha256": model_digest,
        "project": {**root_carrier.record(), "parameters": layout},
        "components": components,
        "packages": {},  # C214 Endpoints are not C30 Component Seeds.
    }
    serialized = json.dumps(
        structure, sort_keys=True, separators=(",", ":")
    ).encode()
    snapshot = parse_structure(serialized)
    owners = realization_component_paths(root, control, snapshot, bindings)
    for path, cid in bindings.items():
        if owners.get(path) != cid:
            raise ValueError(f"C30 ownership does not bind {cid} to {path}")
    return {
        "control_root": str(control),
        "structure": structure,
        "config": config,
        "bindings": bindings,
        "evidence": {
            "model_sha256": model_digest,
            "declarations_sha256": _sha(policy_bytes),
            "carrier_inventory_sha256": _sha(
                json.dumps(
                    {
                        path: carrier.digest
                        for path, carrier in carriers.items()
                    },
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode()
            ),
            "project": root_carrier.ref,
            "structure_sha256": _sha(serialized),
            "python_roots": config["python_roots"],
            "components": len(components),
            "endpoints": len(endpoints),
            "carriers": len(carriers),
        },
    }


def _coverage(root, inputs):
    """Verify C61's actual capture and resolver, not just on-disk owner paths."""
    from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61.RESOLUTION.code_access_occurrences import (
        code_access_occurrences,
    )
    from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61.SOURCE_CAPTURE.SOURCE_CAPTURE__shared import (
        capture,
    )

    config = inputs["config"]
    sources = capture(root, None, tuple(config.get("include", ())))
    packages, occurrences = code_access_occurrences(
        root,
        sources,
        tuple(config["python_roots"]),
        python_image_imports=config.get("python_image_imports"),
    )
    folders = {PurePosixPath(path).parent for path in sources} | packages
    snapshot = parse_structure(json.dumps(inputs["structure"]).encode())
    owners = realization_component_paths(
        root, inputs["control_root"], snapshot, folders
    )
    for path, cid in inputs["bindings"].items():
        if owners.get(path) != cid:
            raise ValueError(
                f"Captured sources do not bind Component {cid}: {path}"
            )
    scoped = [
        site
        for site in occurrences
        if PurePosixPath(site.source_path).is_relative_to(STUDIO_PATH)
    ]
    if not any(site.status == "internal" for site in scoped):
        raise ValueError(
            "No internal import resolved in the C200 source capture"
        )
    unresolved = 0
    for site in scoped:
        if (
            site.status not in {"internal", "asset", "external"}
            or site.unit == "*"
        ):
            print(
                f"{site.source_path}:{site.line}:{site.column + 1}: "
                f"incomplete Studio import resolution: {site.written} ({site.status})",
                file=sys.stderr,
            )
            unresolved += 1
    inputs["incomplete"] = bool(unresolved)
    inputs["evidence"].update(
        {
            "scoped_imports": len(scoped),
            "resolved_internal_imports": sum(
                site.status == "internal" for site in scoped
            ),
            "unresolved_imports": unresolved,
        }
    )


def main():
    for line in sys.stdin.buffer:
        try:
            request = _json(line)
            root = Path(request["root"]).resolve(strict=True)
            model, digest, carriers, declarations = request["inputs"]
            inputs = prepare(
                root, Path(model), digest, Path(carriers), Path(declarations)
            )
            _coverage(root, inputs)
            response = {"result": inputs}
        except (
            OSError,
            ValueError,
            RuntimeError,
            TypeError,
            KeyError,
            AttributeError,
        ) as error:
            response = {"error": str(error)}
        print(json.dumps(response), flush=True)


if __name__ == "__main__":
    main()
