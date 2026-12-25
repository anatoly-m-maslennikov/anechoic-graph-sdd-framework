"""Interpreter for the checked Stage 1 MCP effect-case export.

The Spec owns the case roster, order, bindings, and receipt dependencies.  This
module validates and interprets that emitted plan; it deliberately contains no
parallel list of cases or invocation variants.
"""

import json
import re
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path, PurePosixPath

import yaml

_SCHEMA = "stage1-mcp-effect-cases/v1"
_REQUIRED_SOURCES = {
    "ActiveEndpointSources.olean",
    "ReleaseToolCoverage.olean",
    "ReleaseEffectTrace.olean",
}


def _fail(message):
    raise ValueError(f"Invalid generated Stage 1 effect cases: {message}")


def _load_payload(path):
    path = Path(path)
    try:
        raw = path.read_bytes()
        return json.loads(raw), sha256(raw).hexdigest()
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(
            f"Could not read generated Stage 1 effect cases: {path}"
        ) from error


def _string_list(value, label):
    if not isinstance(value, list) or not all(
        isinstance(item, str) and item for item in value
    ):
        _fail(f"{label} is not a non-empty-string list")
    if len(value) != len(set(value)):
        _fail(f"{label} contains duplicates")
    return tuple(value)


def _field_names(value, label):
    if not isinstance(value, list):
        _fail(f"{label} is not a list")
    names = []
    for schema_field in value:
        if not isinstance(schema_field, dict) or set(schema_field) != {
            "name",
            "shape",
        }:
            _fail(f"{label} has a malformed field")
        if not isinstance(schema_field["name"], str) or not isinstance(
            schema_field["shape"], str
        ):
            _fail(f"{label} field is not string-valued")
        names.append(schema_field["name"])
    return _string_list(names, label)


def _validate_carrier(carrier, role, binding, case_id):
    fields = {"component", "endpoint", "path", "atom_id", "revision", "sha256"}
    if not isinstance(carrier, dict) or set(carrier) != fields:
        _fail(f"{case_id} {role} carrier shape is not exact")
    component = {
        "mcp": binding["mcp_component"],
        "backend": binding["backend_component"],
        "provider": binding["provider_component"],
    }[role]
    if carrier["component"] != component or not isinstance(carrier["endpoint"], str) or not carrier["endpoint"]:
        _fail(f"{case_id} {role} carrier disagrees with the checked route")
    if role != "mcp" and carrier["endpoint"] != binding[f"{role}_endpoint"]:
        _fail(f"{case_id} {role} carrier endpoint disagrees with the checked route")
    path = carrier["path"]
    if not isinstance(path, str) or not path or path.startswith("/") or "\\" in path:
        _fail(f"{case_id} {role} carrier path is invalid")
    parsed = PurePosixPath(path)
    if (
        parsed.name == "."
        or parsed.suffix != ".md"
        or any(part in {".", "..", "01_draft", "02_ready", "09_archived"} for part in parsed.parts)
    ):
        _fail(f"{case_id} {role} carrier path is non-current")
    atom_id, revision, digest = (
        carrier["atom_id"],
        carrier["revision"],
        carrier["sha256"],
    )
    if (
        not isinstance(atom_id, str)
        or not re.fullmatch(r"AN-S-[1-9][0-9]*", atom_id)
        or not parsed.name.startswith(f"{atom_id}-")
        or "@" in parsed.name
        or not isinstance(revision, str)
        or not re.fullmatch(r"[1-9][0-9]*", revision)
        or not isinstance(digest, str)
        or not re.fullmatch(r"[0-9a-f]{64}", digest)
    ):
        _fail(f"{case_id} {role} carrier identity is invalid")


def _validate_provenance(provenance, binding, case_id):
    if not isinstance(provenance, dict) or set(provenance) != {
        "mcp", "backend", "provider"
    }:
        _fail(f"{case_id} carrier provenance shape is not exact")
    for role in ("mcp", "backend", "provider"):
        _validate_carrier(provenance[role], role, binding, case_id)
    identities = [
        (provenance[role]["component"], provenance[role]["endpoint"])
        for role in ("mcp", "backend", "provider")
    ]
    if len(identities) != len(set(identities)):
        _fail(f"{case_id} carrier provenance is ambiguous")


def _validate_binding(binding, case_id):
    fields = {
        "mcp_component",
        "mcp_method",
        "backend_component",
        "backend_endpoint",
        "provider_component",
        "provider_endpoint",
        "public_tool",
    }
    if not isinstance(binding, dict) or set(binding) != fields:
        _fail(f"{case_id} binding shape is not exact")
    if any(not isinstance(value, str) or not value for value in binding.values()):
        _fail(f"{case_id} binding contains an invalid value")
    if (
        binding["mcp_component"],
        binding["mcp_method"],
        binding["backend_component"],
    ) != ("C207", "tools/call", "C206"):
        _fail(f"{case_id} does not preserve the C207-to-C206 binding")
    if binding["provider_endpoint"] != binding["public_tool"]:
        _fail(f"{case_id} does not preserve the routed public tool")


def _validate_case(case, preceding_ids):
    fields = {
        "case_id",
        "prior_receipts",
        "argument_fields",
        "action",
        "input_variant",
        "authoring_mode",
        "endpoint_binding",
        "carrier_provenance",
        "input_shape",
    }
    csv_fields = fields | {"csv_fixture"}
    if not isinstance(case, dict) or (
        set(case) != fields and set(case) != csv_fields
    ):
        _fail("case shape is not exact")
    for name in ("case_id", "action", "input_variant", "authoring_mode"):
        if not isinstance(case[name], str) or not case[name]:
            _fail(f"case {name} is invalid")
    case_id = case["case_id"]
    predecessors = _string_list(case["prior_receipts"], f"{case_id} prior receipts")
    arguments = _string_list(case["argument_fields"], f"{case_id} arguments")
    if any(predecessor not in preceding_ids for predecessor in predecessors):
        _fail(f"{case_id} has a missing or forward prior receipt")
    _validate_binding(case["endpoint_binding"], case_id)
    _validate_provenance(case["carrier_provenance"], case["endpoint_binding"], case_id)
    shape = case["input_shape"]
    if not isinstance(shape, dict) or set(shape) != {"required", "optional"}:
        _fail(f"{case_id} input shape is not exact")
    required = _field_names(shape["required"], f"{case_id} required")
    optional = _field_names(shape["optional"], f"{case_id} optional")
    if set(required) & set(optional):
        _fail(f"{case_id} repeats an input field")
    if not set(arguments) <= set(required) | set(optional):
        _fail(f"{case_id} argument fields are not accepted inputs")
    fixture = case.get("csv_fixture")
    if case["input_variant"] == "query.complete_csv":
        # The generated row must bind C207's delivery path and C221's query
        # route independently; neither a local fixture nor a C221 writer is
        # accepted as provenance for the external CSV reply.
        binding = case["endpoint_binding"]
        provenance = case["carrier_provenance"]
        if (
            binding["mcp_component"] != "C207"
            or binding["provider_component"] != "C221"
            or binding["public_tool"] != "query_run"
            or provenance["mcp"]["component"] != "C207"
            or provenance["provider"]["component"] != "C221"
        ):
            _fail(f"{case_id} CSV delivery/query provenance is incomplete")
        if set(arguments) != {"sql", "result_format"}:
            _fail(f"{case_id} CSV arguments are not exact")
        if not isinstance(fixture, dict) or set(fixture) != {
            "sql",
            "columns",
            "rows",
        }:
            _fail(f"{case_id} CSV fixture shape is not exact")
        assert isinstance(fixture, dict)
        sql, columns, rows = (
            fixture["sql"],
            fixture["columns"],
            fixture["rows"],
        )
        if not isinstance(sql, str) or not sql.strip() or "\x00" in sql:
            _fail(f"{case_id} CSV SQL is invalid")
        if not isinstance(columns, list) or not all(
            isinstance(column, str) for column in columns
        ):
            _fail(f"{case_id} CSV columns are not a string list")
        if not isinstance(rows, list) or any(
            not isinstance(row, list)
            or len(row) != len(columns)
            or not all(isinstance(value, str) for value in row)
            for row in rows
        ):
            _fail(f"{case_id} CSV rows are not a rectangular string matrix")
    elif fixture is not None:
        _fail(f"{case_id} has a CSV fixture for a non-CSV variant")
    return case_id


def _validate_payload(payload):
    if not isinstance(payload, dict) or set(payload) != {
        "schema",
        "checked_sources",
        "cases",
    }:
        _fail("top-level shape is not exact")
    if payload["schema"] != _SCHEMA or not isinstance(payload["cases"], list):
        _fail("schema or cases is invalid")
    sources = _string_list(payload["checked_sources"], "checked sources")
    if set(sources) != _REQUIRED_SOURCES:
        _fail("checked sources do not identify the compiled route export")
    if not payload["cases"]:
        _fail("case list is empty")
    cases = {}
    for case in payload["cases"]:
        case_id = _validate_case(case, cases)
        if case_id in cases:
            _fail("case identities are duplicated")
        cases[case_id] = case
    return cases


def _verify_carrier_bytes(path, root, pin):
    try:
        if path.resolve(strict=True) != path or not path.is_relative_to(root):
            _fail(f"carrier is not a direct checkout file: {pin['path']}")
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != pin["sha256"]:
            _fail(f"carrier bytes differ from the checked export: {pin['path']}")
        prefix, opening, remainder = raw.decode("utf-8").partition("---\n")
        header, closing, _ = remainder.partition("\n---\n")
        if prefix or not opening or not closing:
            _fail(f"carrier has no authored header: {pin['path']}")
        metadata = yaml.safe_load(header)
    except (OSError, UnicodeError, yaml.YAMLError) as error:
        raise ValueError(f"Cannot verify generated carrier: {pin['path']}") from error
    state = metadata.get("state") if isinstance(metadata, dict) else None
    if (
        not isinstance(state, dict)
        or metadata.get("atom_id") != pin["atom_id"]
        or state.get("status") != "active"
        or type(state.get("version")) is not int
        or str(state["version"]) != pin["revision"]
    ):
        _fail(f"carrier is not the checked Active revision: {pin['path']}")


@dataclass
class Stage1EffectCases:
    """Validated generated plan; effects are receipted in generated order."""

    cases: dict
    plan_sha256: str
    dispatched: list = field(default_factory=list)
    verified: list = field(default_factory=list)

    @classmethod
    def load(cls, path):
        payload, digest = _load_payload(path)
        return cls(_validate_payload(payload), digest)

    def verify_current_carriers(self, studio_atoms):
        """Check the generated route provenance against a frozen Studio Atom tree."""
        root = Path(studio_atoms).resolve(strict=True)
        checked = {}
        for case in self.cases.values():
            for pin in case["carrier_provenance"].values():
                relative = pin["path"]
                if relative in checked:
                    if checked[relative] != pin:
                        _fail(f"conflicting carrier pins: {relative}")
                    continue
                _verify_carrier_bytes(root / relative, root, pin)
                checked[relative] = pin
        return len(checked)

    def next_case(self):
        """Select the next closed generated row whose receipts are present."""
        if len(self.dispatched) == len(self.cases):
            return None
        case_id = tuple(self.cases)[len(self.dispatched)]
        case = self.cases[case_id]
        if any(predecessor not in self.verified for predecessor in case["prior_receipts"]):
            raise RuntimeError(f"Generated Stage 1 prior receipt is absent: {case_id}")
        return case

    def dispatch(self, case, arguments):
        """Invoke exactly the selected generated row and no authored substitute."""
        selected = self.next_case()
        if case is not selected:
            raise RuntimeError("Generated Stage 1 invocation did not use its selected row")
        binding = case["endpoint_binding"]
        if not isinstance(arguments, dict) or set(arguments) != set(
            case["argument_fields"]
        ):
            raise RuntimeError(
                f"Generated Stage 1 dispatch differs from {case['case_id']}"
            )
        self.dispatched.append(case["case_id"])
        return binding["public_tool"]

    def verified_effect(self, case_id=None):
        """Record an independent oracle only for the most recent invocation."""
        case_id = case_id or (self.dispatched[-1] if self.dispatched else None)
        if (
            case_id is None
            or case_id not in self.dispatched
            or case_id in self.verified
            or case_id != self.dispatched[len(self.verified)]
        ):
            raise RuntimeError("Generated Stage 1 case was not independently verified")
        self.verified.append(case_id)

    def complete(self):
        if self.verified != list(self.cases):
            raise RuntimeError("Generated Stage 1 cases were not all verified in order")

    def receipt(self):
        self.complete()
        return {
            "schema": _SCHEMA,
            "plan_sha256": self.plan_sha256,
            "verified_case_ids": list(self.verified),
        }
