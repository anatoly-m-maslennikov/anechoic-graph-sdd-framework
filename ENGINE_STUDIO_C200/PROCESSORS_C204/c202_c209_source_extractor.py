"""Extract structural source-binding evidence for the nine C202/C209 endpoints.

Dependencies: Python 3.11+ standard library only. Rust parsing deliberately uses
an offline, lock-pinned `syn` helper beside this program; it requires `cargo`
and the C202 Cargo registry cache, but never builds the DuckDB package.

`extract` validates the sidecar subset and writes observations.  `lean-evidence`
turns an already extracted observation document into a Lean guard file.  Source
binding establishes source identity only; it is not behavior proof.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, NoReturn

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

TOOL_DIR = Path(__file__).resolve().parent
RUST_PARSER = TOOL_DIR / "c202_c209_rust_ast"
STUDIO = Path("_anechoic_anechoic/ENGINE_STUDIO_C200")
C202 = Path("ENGINE_STUDIO_C200/DB_SERVER_C202/DB_KERNEL_C115/src/c202")
C209 = Path("ENGINE_STUDIO_C200/LIBRARIES/DB_ADAPTER_C209")


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class Endpoint:
    component: str
    owner: str
    endpoint_id: str
    stem: str
    atom_id: str
    revision: int
    source_root: Path
    source_name: str
    language: str

    @property
    def pin(self) -> str:
        return f"{self.atom_id}@{self.revision}"

    @property
    def source_relative(self) -> Path:
        return self.source_root / self.stem / self.source_name

    @property
    def sidecar_relative(self) -> Path:
        return self.source_root / self.stem / f"{self.stem}__spec_bind.yaml"


ENDPOINTS = (
    Endpoint(
        "C202",
        "dbServer",
        "EP1",
        "create_database",
        "AN-S-5339",
        2,
        C202,
        "mod.rs",
        "rust",
    ),
    Endpoint(
        "C202",
        "dbServer",
        "EP2",
        "open_database",
        "AN-S-5340",
        3,
        C202,
        "mod.rs",
        "rust",
    ),
    Endpoint(
        "C202",
        "dbServer",
        "EP3",
        "execute_query",
        "AN-S-5341",
        2,
        C202,
        "mod.rs",
        "rust",
    ),
    Endpoint(
        "C202",
        "dbServer",
        "EP4",
        "health",
        "AN-S-5418",
        1,
        C202,
        "mod.rs",
        "rust",
    ),
    Endpoint(
        "C209",
        "dbAdapter",
        "EP5",
        "provision_database",
        "AN-S-5346",
        2,
        C209,
        "provision_database__shared.py",
        "python",
    ),
    Endpoint(
        "C209",
        "dbAdapter",
        "EP6",
        "open_read",
        "AN-S-5342",
        2,
        C209,
        "open_read__shared.py",
        "python",
    ),
    Endpoint(
        "C209",
        "dbAdapter",
        "EP7",
        "open_write",
        "AN-S-5343",
        2,
        C209,
        "open_write__shared.py",
        "python",
    ),
    Endpoint(
        "C209",
        "dbAdapter",
        "EP8",
        "read_sql",
        "AN-S-5344",
        2,
        C209,
        "read_sql__shared.py",
        "python",
    ),
    Endpoint(
        "C209",
        "dbAdapter",
        "EP9",
        "write_sql",
        "AN-S-5345",
        2,
        C209,
        "write_sql__shared.py",
        "python",
    ),
)

SIDECAR = re.compile(
    r"\Aimplements:\n  - (AN-S-[0-9]+@[1-9][0-9]*)\n\Z", re.ASCII
)
ACTIVE_STATUS = re.compile(r"^  status: active$", re.MULTILINE | re.ASCII)
ACTIVE_ID = re.compile(r"^atom_id: (AN-S-[0-9]+)$", re.MULTILINE | re.ASCII)
ACTIVE_VERSION = re.compile(
    r"^  version: ([1-9][0-9]*)$", re.MULTILINE | re.ASCII
)
ACTIVE_COMPONENT = re.compile(
    r"^  component: (C[0-9]+)$", re.MULTILINE | re.ASCII
)
SUMMARY = re.compile(r"^## Summary\n\n([^\n]+)\n", re.MULTILINE)


def fail(message: str) -> NoReturn:
    raise ValueError(message)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path | None, document: dict[str, Any]) -> None:
    text = json.dumps(document, indent=2, sort_keys=True) + "\n"
    if path is None:
        print(text, end="")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def read_active_atoms(repo: Path) -> dict[str, dict[str, str | int]]:
    """Read selected active Atom revisions directly, rather than declarations."""
    found: dict[str, dict[str, str | int]] = {}
    required_ids = {entry.atom_id for entry in ENDPOINTS}
    root = repo / STUDIO
    for path in root.rglob("AN-S-*.md"):
        relative = path.relative_to(root)
        if {"02_ready", "09_archived"}.intersection(relative.parts):
            continue
        text = path.read_text(encoding="utf-8")
        front, separator, _ = text.partition("\n---\n")
        if (
            not separator
            or not front.startswith("---\n")
            or not ACTIVE_STATUS.search(front)
        ):
            continue
        identifiers = ACTIVE_ID.findall(front)
        if len(identifiers) != 1 or identifiers[0] not in required_ids:
            continue
        versions = ACTIVE_VERSION.findall(front)
        components = ACTIVE_COMPONENT.findall(front)
        summaries = SUMMARY.findall(text)
        if len(versions) != 1 or len(components) != 1 or len(summaries) != 1:
            fail(
                f"active Atom has ambiguous identity/version/component/name: {relative}"
            )
        atom_id = identifiers[0]
        if atom_id in found:
            fail(
                f"{atom_id}: expected one active Atom, found {found[atom_id]['path']} and {relative}"
            )
        found[atom_id] = {
            "path": relative.as_posix(),
            "version": int(versions[0]),
            "component": components[0],
            "name": summaries[0],
            "sha256": sha256(path),
        }
    return found


def parse_sidecar(path: Path) -> str:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        fail(f"missing canonical sidecar: {path}")
    match = SIDECAR.fullmatch(text)
    if not match:
        fail(
            f"sidecar must be exactly 'implements:\\n  - AN-S-xxx@rev\\n': {path}"
        )
    return match[1]


def top_level_python(path: Path, stem: str) -> tuple[int, int]:
    source = path.read_bytes()
    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as error:
        fail(f"invalid Python syntax in {path}: {error}")
    matches = [
        node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name == stem
    ]
    if len(matches) != 1:
        fail(
            f"{path}: expected exactly one top-level function named {stem}, found {len(matches)}"
        )
    node = matches[0]
    if node.end_lineno is None:
        fail(f"{path}: Python AST did not provide end coordinates")
    return node.lineno, node.end_lineno


def top_level_rust(path: Path, stem: str) -> tuple[int, int]:
    cargo = shutil.which("cargo")
    if cargo is None:
        fail(
            "Rust source parsing requires cargo and the lock-pinned syn helper; cargo is not installed"
        )
    if (
        not (RUST_PARSER / "Cargo.toml").is_file()
        or not (RUST_PARSER / "Cargo.lock").is_file()
    ):
        fail(f"missing lock-pinned Rust parser helper: {RUST_PARSER}")
    with tempfile.TemporaryDirectory(prefix="c202-c209-syn-") as target:
        result = subprocess.run(
            [
                cargo,
                "run",
                "--quiet",
                "--offline",
                "--locked",
                "--manifest-path",
                str(RUST_PARSER / "Cargo.toml"),
                "--",
                str(path),
                stem,
            ],
            text=True,
            capture_output=True,
            check=False,
            env={**os.environ, "CARGO_TARGET_DIR": target},
        )
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        fail(f"syn failed to parse {path}: {detail}")
    fields = result.stdout.strip().split("\t")
    if len(fields) != 2 or not all(
        field.isdecimal() and int(field) > 0 for field in fields
    ):
        fail(
            f"syn helper emitted invalid source coordinates for {path}: {result.stdout!r}"
        )
    return int(fields[0]), int(fields[1])


def require_exact_sidecar_locations(repo: Path) -> None:
    expected = {entry.sidecar_relative.as_posix() for entry in ENDPOINTS}
    observed: set[str] = set()
    for root in (repo / C202, repo / C209):
        if root.exists():
            observed.update(
                path.relative_to(repo).as_posix()
                for path in root.rglob("*__spec_bind.yaml")
            )
    foreign = sorted(observed - expected)
    missing = sorted(expected - observed)
    if missing or foreign:
        parts = []
        if missing:
            parts.append("missing=" + ", ".join(missing))
        if foreign:
            parts.append("foreign=" + ", ".join(foreign))
        fail(
            "sidecars must occur once at their canonical endpoint location: "
            + "; ".join(parts)
        )


def extract(repo: Path) -> dict[str, Any]:
    repo = repo.resolve()
    require_exact_sidecar_locations(repo)
    active = read_active_atoms(repo)
    observations = []
    pins: set[str] = set()
    for entry in ENDPOINTS:
        source = repo / entry.source_relative
        sidecar = repo / entry.sidecar_relative
        if not source.is_file():
            fail(f"missing source module: {source}")
        pin = parse_sidecar(sidecar)
        if pin != entry.pin:
            fail(f"{sidecar}: expected active pin {entry.pin}, found {pin}")
        if pin in pins:
            fail(f"duplicate sidecar pin: {pin}")
        pins.add(pin)
        atom = active.get(entry.atom_id)
        if atom is None:
            fail(f"{entry.atom_id}: active Atom not found")
        if (
            atom["version"] != entry.revision
            or atom["component"] != entry.component
            or atom["name"] != entry.stem
        ):
            fail(
                f"{entry.atom_id}: active Atom disagrees with C202/C209 identity/pin for {entry.stem}"
            )
        line, end_line = (
            top_level_rust(source, entry.stem)
            if entry.language == "rust"
            else top_level_python(source, entry.stem)
        )
        observations.append(
            {
                "component": entry.component,
                "formal_component": entry.owner,
                "endpoint_id": entry.endpoint_id,
                "name": entry.stem,
                "pin": pin,
                "package_name": source.parent.name,
                "entry_name": entry.stem,
                "source_name": source.name,
                "language": entry.language,
                "source": entry.source_relative.as_posix(),
                "source_sha256": sha256(source),
                "line": line,
                "end_line": end_line,
                "sidecar": entry.sidecar_relative.as_posix(),
                "sidecar_sha256": sha256(sidecar),
                "active_atom": atom,
            }
        )
    if len(observations) != len(ENDPOINTS) or len(
        {row["name"] for row in observations}
    ) != len(ENDPOINTS):
        fail("C202/C209 source coverage is not unique and exact")
    return {
        "schema": "c202-c209-source-binding-evidence/v1",
        "scope": "nine C202/C209 canonical endpoint sidecars",
        "behavior_status": "unverified",
        "behavior_note": "Source binding identifies top-level source units; it is not behavior proof.",
        "observations": observations,
    }


def lean_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def build_lean_evidence(document: dict[str, Any]) -> str:
    if document.get("schema") != "c202-c209-source-binding-evidence/v1":
        fail("unsupported evidence schema")
    observations = document.get("observations")
    if not isinstance(observations, list) or len(observations) != 9:
        fail("evidence must contain exactly nine observations")
    actual = []
    rendered = []
    for row in observations:
        if not isinstance(row, dict) or any(
            not isinstance(row.get(key), str)
            for key in (
                "formal_component",
                "name",
                "endpoint_id",
                "pin",
                "package_name",
                "entry_name",
                "source_name",
            )
        ):
            fail(
                "evidence observation has no typed formal identity or observed name"
            )
        first, last = row.get("line"), row.get("end_line")
        if (
            type(first) is not int
            or type(last) is not int
            or not 0 < first <= last
        ):
            fail("evidence has invalid source coordinates")
        owner, name, endpoint_id, pin = (
            row[key]
            for key in ("formal_component", "name", "endpoint_id", "pin")
        )
        actual.append((owner, name, endpoint_id, pin))
        rendered.append(
            f"⟨⟨.{owner}, {lean_string(name)}, {lean_string(endpoint_id)}, {lean_string(pin)}⟩, "
            f"{lean_string(row['package_name'])}, {lean_string(row['entry_name'])}, "
            f"{lean_string(row['source_name'])}, {first}, {last}⟩"
        )
    expected = [
        (entry.owner, entry.stem, entry.endpoint_id, entry.pin)
        for entry in ENDPOINTS
    ]
    if actual != expected:
        fail(
            "evidence formal identities do not have canonical C202/C209 order, component, EP, name, and pin"
        )
    rendered = ",\n  ".join(rendered)
    return f"""import C202C209SidecarChecks

namespace C202C209SidecarEvidence

open C202C209SidecarChecks

def observed : List ObservedSource := [
  {rendered}
]

#guard observesCanonicalBindings observed
#guard !observesCanonicalBindings (observed.drop 1)
#guard match observed with
  | source :: rest =>
    !observesCanonicalBindings (source :: source :: rest) &&
      !observesCanonicalBindings ({{ source with entryName := "renamed" }} :: rest) &&
      !observesCanonicalBindings ({{ source with sourceName := "renamed" }} :: rest)
  | [] => false

end C202C209SidecarEvidence
"""


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subcommands = parser.add_subparsers(dest="command", required=True)
    extract_parser = subcommands.add_parser(
        "extract", help="validate source/sidecars and emit JSON evidence"
    )
    extract_parser.add_argument(
        "--repo", type=Path, default=TOOL_DIR.parents[1]
    )
    extract_parser.add_argument("--output", type=Path)
    lean_parser = subcommands.add_parser(
        "lean-evidence", help="render Lean guards from extracted JSON evidence"
    )
    lean_parser.add_argument("--evidence", type=Path, required=True)
    lean_parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "extract":
            write_json(args.output, extract(args.repo))
        else:
            document = json.loads(args.evidence.read_text(encoding="utf-8"))
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(
                build_lean_evidence(document), encoding="utf-8"
            )
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"c202-c209-source-extractor: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
