#!/usr/bin/env python3
"""Construct Draft-only pre-promotion Stage 1 query-delivery evidence.

This is deliberately not a release exporter.  It extends a checked Active
five-row trace only after four exact Draft carrier bytes have been supplied.
The additional CSV branch remains unavailable to the Active release consumer.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path, PurePosixPath
from typing import cast

ACTIVE_SCHEMA = "stage1-mcp-effect-cases/v1"
DRAFT_SCHEMA = "draft-stage1-mcp-effect-cases/v1"
ACTIVE_IDS = [
    "stage1-query-001",
    "stage1-create-002",
    "stage1-status-003",
    "stage1-revise-004",
    "stage1-copy-005",
]
DRAFT_IDS = [
    "stage1-query-001",
    "stage1-query-001-csv",
    "stage1-create-002",
    "stage1-status-003",
    "stage1-revise-004",
    "stage1-copy-005",
]
ROLES = {"mcp": "C207", "backend": "C206", "provider": "C221", "file_adapter": "C210"}


def fail(message: str) -> None:
    raise ValueError(f"Refusing Draft Stage 1 overlay: {message}")


def parse_source(value: str) -> tuple[str, str]:
    role, separator, path = value.partition("=")
    if separator != "=" or role not in ROLES or not path:
        fail("each --draft-source must be ROLE=relative/path.md for mcp, backend, provider, or file_adapter")
    return role, path


def draft_pin(root: Path, role: str, relative: str) -> dict[str, str]:
    path = root / PurePosixPath(relative)
    try:
        resolved = path.resolve(strict=True)
        if not resolved.is_relative_to(root) or resolved != path:
            fail(f"{role} source is not a direct file under the supplied Studio tree: {relative}")
        parts = PurePosixPath(relative).parts
        if "01_draft" not in parts or path.suffix != ".md" or "@" not in path.name:
            fail(f"{role} source is not an explicitly staged Draft carrier: {relative}")
        raw = path.read_bytes()
        prefix, opening, remainder = raw.decode("utf-8").partition("---\n")
        header, closing, _ = remainder.partition("\n---\n")
        if prefix or not opening or not closing:
            fail(f"{role} source has no authored YAML header: {relative}")
    except (OSError, UnicodeError) as error:
        raise ValueError(f"Cannot read {role} Draft source: {relative}") from error
    def nested_value(section: str, key: str) -> str | None:
        active = False
        for line in header.splitlines():
            if line == f"{section}:":
                active = True
                continue
            if active and line and not line[0].isspace():
                return None
            if active:
                match = re.fullmatch(rf"[ \t]+{re.escape(key)}:[ \t]*(.*)", line)
                if match:
                    return match.group(1).strip(" '\"")
        return None

    atom_match = re.search(r"^atom_id:[ \t]*(AN-S-[1-9][0-9]*)[ \t]*$", header, re.MULTILINE)
    atom_id = atom_match.group(1) if atom_match else None
    component = nested_value("container", "component")
    status = nested_value("state", "status")
    version_text = nested_value("state", "version")
    version = int(version_text) if version_text and version_text.isdecimal() else None
    if (
        component != ROLES[role]
        or status != "draft"
        or not isinstance(atom_id, str)
        or not isinstance(version, int)
        or not path.name.startswith(f"{atom_id}@{version}-draft-")
    ):
        fail(f"{role} source is not the exact Draft carrier for {ROLES[role]}: {relative}")
    return {
        "component": ROLES[role],
        "path": relative,
        "atom_id": cast(str, atom_id),
        "revision": str(version),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def csv_fixture() -> dict[str, object]:
    """A deterministic complete UTF-8 matrix; no host/database result is claimed."""
    columns = ["ordinal", "label", "note"]
    rows = [[str(index), f"row-{index:03d}", f"café 東京 λ payload {index:03d}"] for index in range(192)]
    return {
        "sql": "SELECT ordinal, label, note FROM stage1_draft_fixture ORDER BY ordinal",
        "columns": columns,
        "rows": rows,
    }


def load_active(path: Path) -> dict[str, object]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(f"Cannot read checked Active trace: {path}") from error
    if not isinstance(payload, dict) or payload.get("schema") != ACTIVE_SCHEMA:
        fail("base trace is not the checked Active Stage 1 schema")
    cases = payload.get("cases")
    if not isinstance(cases, list) or [case.get("case_id") for case in cases if isinstance(case, dict)] != ACTIVE_IDS:
        fail("base trace is not the exact five-row checked Active trace")
    sources = payload.get("checked_sources")
    if not isinstance(sources, list) or set(sources) != {
        "ActiveEndpointSources.olean", "ReleaseToolCoverage.olean", "ReleaseEffectTrace.olean"
    }:
        fail("base trace does not identify the checked Active formal sources")
    return payload


def build(payload: dict[str, object], pins: dict[str, dict[str, str]]) -> dict[str, object]:
    cases = payload["cases"]
    assert isinstance(cases, list)
    query = cases[0]
    if not isinstance(query, dict) or query.get("input_variant") != "query.inline_read_only":
        fail("checked Active query row is not the preserved inline branch")
    binding = query.get("endpoint_binding")
    if not isinstance(binding, dict) or (
        binding.get("mcp_component"), binding.get("backend_component"), binding.get("provider_component"),
        binding.get("public_tool")
    ) != ("C207", "C206", "C221", "query_run"):
        fail("checked Active query routing is not the required C207/C206/C221 path")
    fixture = csv_fixture()
    encoded = json.dumps({"columns": fixture["columns"], "rows": fixture["rows"]}, ensure_ascii=False,
                         sort_keys=True, separators=(",", ":")).encode("utf-8")
    if len(encoded) < 4096:
        fail("deterministic CSV fixture does not exceed the 4096-byte UTF-8 boundary")
    csv_case = {
        "case_id": "stage1-query-001-csv",
        "prior_receipts": [],
        "argument_fields": ["sql", "result_format"],
        "action": "query",
        "input_variant": "query.complete_csv",
        "authoring_mode": "none",
        "endpoint_binding": binding,
        "draft_carrier_provenance": pins,
        "csv_fixture": fixture,
    }
    result = {
        "schema": DRAFT_SCHEMA,
        "status": "draft-pre-promotion-evidence",
        "active_route_checked_sources": payload["checked_sources"],
        "draft_checked_sources": [
            "DraftQueryRunResultDelivery.lean",
            "DraftQueryRunResultDeliveryChecks.lean",
            "DraftQueryRunOwnerSolution.lean",
            "DraftQueryRunOwnerSolutionChecks.lean",
            "DraftMcpCallToolResultDelivery.lean",
        ],
        "cases": [cases[0], csv_case, *cases[1:]],
    }
    if [case["case_id"] for case in result["cases"]] != DRAFT_IDS:
        fail("Draft overlay did not preserve the exact lifecycle ordering")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--studio-root", required=True, type=Path)
    parser.add_argument("--base", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--draft-source", action="append", default=[])
    args = parser.parse_args()
    try:
        root = args.studio_root.resolve(strict=True)
        if not args.output.is_absolute():
            fail("output must be an absolute path")
        sources = dict(parse_source(value) for value in args.draft_source)
        if set(sources) != set(ROLES):
            missing = ", ".join(sorted(set(ROLES) - set(sources)))
            extra = ", ".join(sorted(set(sources) - set(ROLES)))
            fail(f"exactly one Draft source is required for every delivery owner; missing: {missing or 'none'}; extra: {extra or 'none'}")
        pins = {role: draft_pin(root, role, relative) for role, relative in sources.items()}
        output = args.output.resolve(strict=False)
        if output.exists():
            fail(f"refusing to replace existing evidence: {output}")
        output.parent.mkdir(parents=True, exist_ok=True)
        result = build(load_active(args.base), pins)
        output.write_text(json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")
        print(f"PASS exported Draft-only Stage 1 overlay: {output}")
        return 0
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
