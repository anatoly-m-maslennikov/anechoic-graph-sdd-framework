"""Compare the declared C45 Tool API with its active HTTP Contract."""

import hashlib
from pathlib import Path

from importlib import import_module as _import_module

_adapters = _import_module(
    "FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared"
)
_base = (
    "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_SPECIFICATION_C94."
)
_reader = _import_module(
    _base + "LAYER_2_SPEC_READING_C83.SPECIFICATION_MODEL_C85._package__shared"
)
_translator = _import_module(
    _base + "LAYER_3_LEAN_TRANSLATOR_C84._package__shared"
)
_comparison = _import_module(
    _base + "LAYER_4_SPEC_COMPARISON_C88._package__shared"
)
component_contract_fences = _adapters.component_contract_fences
parse_carrier = _adapters.parse_carrier
parse_component_manifest = _adapters.parse_component_manifest
parse_contract = _reader.parse_contract
lean_string = _translator.lean_string
manifest_tool_api = _comparison.manifest_tool_api

_BASE = "_anechoic_anechoic/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/IWE_CONSOLE_C43/"
_PATHS = {
    "manifest": _BASE
    + (
        "01_TIER_1_ARCHITECTURE/AN-S-3059-SPEC-COMPONENT_MANIFEST--declare-iwe"
        "-console-backend.md"
    ),
    "solution_legacy": _BASE
    + (
        "FEATURE_IWE_CONSOLE_BACKEND_C45/01_TIER_1_ARCHITECTURE/AN-S-3371-DES-"
        "DECISION--run-one-validated-read-only-workbench-query.md"
    ),
    "solution": _BASE
    + (
        "FEATURE_IWE_CONSOLE_BACKEND_C45/AN-S-3371-DES-SOLUTION--"
        "run-one-validated-read-only-workbench-query.md"
    ),
}


def _carrier(root, name, identity, component):
    paths = [name, "solution_legacy"] if name == "solution" else [name]
    candidates = []
    for key in paths:
        path = Path(root) / _PATHS[key]
        if not path.exists():
            continue
        raw = path.read_bytes()
        parsed = parse_carrier(raw, path)
        if parsed.metadata.get("state", {}).get("status") == "active":
            candidates.append((key, raw, parsed))
    if len(candidates) != 1:
        raise ValueError("expected exactly one active " + name)
    key, raw, parsed = candidates[0]
    meta = parsed.metadata
    state = meta.get("state", {})
    if (
        meta.get("atom_id") != identity
        or meta.get("atom_family") != "SPEC"
        or meta.get("container", {}).get("component") != component
        or state.get("status") != "active"
        or type(state.get("version")) is not int
    ):
        raise ValueError("invalid " + name + " identity or state")
    if name == "solution":
        tier = 0 if key == "solution" else 1
        template = meta.get("context", {}).get("template")
        allowed = {"solution"} if tier == 0 else {"solution", "decision"}
        if (
            type(meta.get("tier")) is not int
            or meta["tier"] != tier
            or not isinstance(template, str)
            or template.casefold() not in allowed
        ):
            raise ValueError("invalid solution tier or template")
    return parsed, {
        "path": _PATHS[key],
        "atom_id": identity,
        "version": state["version"],
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def _manifest_api(manifest):
    if (
        manifest.metadata.get("tier") != 1
        or manifest.metadata.get("context", {}).get("template")
        != "component_manifest"
    ):
        raise ValueError("invalid Manifest tier or template")
    fields = parse_component_manifest(manifest.body, tier=1)[0]
    if fields.get("component_id") != "C45":
        raise ValueError("Manifest does not declare C45")
    api = (
        fields.get("boundaries", {})
        .get("io", {})
        .get("server", {})
        .get("tool_api")
    )
    if not isinstance(api, dict):
        raise TypeError(
            "Manifest boundaries.io.server.tool_api is missing or invalid"
        )
    return api


def _facts(root):
    manifest, me = _carrier(root, "manifest", "AN-S-3059", "C43")
    solution, se = _carrier(root, "solution", "AN-S-3371", "C45")
    if solution.metadata.get("tier") == 0:
        relations = solution.metadata.get("relations")
        pins = (
            relations.get("ANSWERS") if isinstance(relations, dict) else None
        )
        target = f"AN-S-3059@{me['version']}"
        if not isinstance(pins, list) or target not in pins:
            raise ValueError("missing exact ANSWERS link to active Manifest")
    api = _manifest_api(manifest)
    fences = list(component_contract_fences(manifest.body) or ())
    if len(fences) != 1 or fences[0][0] != "python contract":
        raise ValueError("expected exactly one python contract formal claim")
    claim = parse_contract(fences[0][1])
    outcomes = claim["outcomes"]
    facts = dict(claim["facts"])
    endpoint = claim["endpoint"] if "endpoint" in claim else claim["operation"]
    expected = {"operation": [endpoint]}
    for key in (
        "interface.protocol",
        "interface.transport",
        "input_format.fields",
        "error_handling.error_fields",
    ):
        if key in facts:
            expected[key] = facts[key]
    observed, extra = manifest_tool_api(api)
    return (
        observed,
        expected,
        facts,
        outcomes,
        extra,
        solution,
        {"manifest": me, "contract": dict(me), "solution": se},
    )


def _expected_lean(expected):
    values = ", ".join(
        f"({lean_string(k)}, [{', '.join(lean_string(v) for v in vals)}])"
        for k, vals in sorted(expected.items())
    )
    expected_lean = (
        "namespace BackendHttpContract\n"
        "def expected : List (String × Nat × String) := []\n"
        f"def expectedChecks : List (String × List String) := [{values}]\n"
        "end BackendHttpContract\n"
    )
    return expected_lean
