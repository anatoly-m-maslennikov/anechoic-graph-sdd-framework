"""Deliver the registered Beta formal sources as importable component packages."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from graphlib import TopologicalSorter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from shutil import copy2
import subprocess


FORMAL = Path(__file__).resolve().parents[1]
REPO = FORMAL.parents[4]
BETA = FORMAL.parents[1]
FENCE = re.compile(rb" {0,3}(`{3,}|~{3,})([^\r\n]*)\r?\n?")
HEADING = re.compile(rb" {0,3}#{1,6} ([^\r\n]+)\r?\n?")
LANGUAGES = {"lean", "python", "sql"}

# Names these sources already have in authored imports.
CONTRACT_NAMES = {
    "C201": "c201_contract", "C202": "DbServerContract",
    "C204": "ProcessorsContract", "C205": "ToolsContract",
    "C209": "DbAdapterContract", "C213": "ModelEngineContract",
    "C218": "AtomLifecycleContract",
}


@dataclass(frozen=True)
class Block:
    source: Path
    section: str
    language: str
    line: int
    body: bytes


def blocks(path):
    section = ""
    opening = None
    lines = path.read_bytes().splitlines(keepends=True)
    for index, line in enumerate(lines):
        fence = FENCE.fullmatch(line)
        if opening is not None:
            if fence and fence[1].startswith(opening) and not fence[2].strip():
                if language in LANGUAGES:
                    body = b"".join(lines[start:index])
                    if not section or not body.strip():
                        raise ValueError(f"{path}:{start + 1}: empty or unnamed formal block")
                    yield Block(path, section, language, start + 1, body)
                opening = None
            continue
        if fence:
            opening = fence[1]
            language = fence[2].strip().decode()
            start = index + 1
        elif heading := HEADING.fullmatch(line):
            section = heading[1].decode()
    if opening is not None and language in LANGUAGES:
        raise ValueError(f"{path}:{start}: unclosed {language} block")


def section_bytes(path, section, language):
    matching = [item.body for item in blocks(path) if (item.section, item.language) == (section, language)]
    if len(matching) != 1:
        raise ValueError(f"{path}: expected one {language} block in {section}")
    return matching[0]


def module_name(text):
    name = re.sub(r"[^a-zA-Z0-9_]+", "_", text).strip("_")
    if not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", name):
        raise ValueError(f"Invalid module name from {text!r}")
    return name


def component_module(owner, section, language):
    if language == "lean":
        if section == "Component Contract":
            return CONTRACT_NAMES.get(owner, f"{owner}_contract")
        if (owner, section) == ("C218", "Solution"):
            return "AtomLifecycleSolution"
        if (owner, section) == ("C201", "Component Boundaries"):
            return "c201_boundaries"
    return f"{owner}_{module_name(section.lower())}"


def carrier_owner(atom):
    opening, header, _ = atom.read_bytes().split(b"---", 2)
    owner = re.search(rb"(?m)^  component: (C[0-9]+)\r?$", header)
    if opening or owner is None:
        raise ValueError(f"{atom}: expected the owning Component ID in the Header")
    return owner[1].decode()


def formal_sources(registration):
    seen = set()
    for row in registration["components"]:
        atom = REPO / row["path"]
        seen.add(atom)
        for block in blocks(atom):
            yield row["component_id"], component_module(row["component_id"], block.section, block.language), [block]
    for row in registration["entries"]:
        atom = REPO / row["path"]
        seen.add(atom)
        parts = list(blocks(atom))
        headings = ["Identity", "Contract declaration", "Solution declaration"]
        if [part.section for part in parts] != headings or any(part.language != "lean" for part in parts):
            raise ValueError(f"{atom}: expected the three ordered Endpoint Lean blocks")
        # These blocks share the imports and scope declared in Identity.
        yield row["owner_id"], f"{row['owner_id']}_{module_name(row['name'])}", parts
    for atom in sorted(BETA.rglob("*.md")):
        if atom in seen or FORMAL in atom.parents or "09_archived" in atom.parts:
            continue
        for block in blocks(atom):
            slug = module_name(atom.stem.split("--", 1)[-1])
            owner = carrier_owner(atom)
            if block.section == "Formal Trait":
                yield owner, f"BehaviorTraits/{slug}", [block]
            elif block.section == "Formal Standard":
                yield owner, f"standards/{slug}", [block]
            elif block.section == "Formal DDL":
                yield owner, f"ddl/{slug}", [block]
            elif block.section == "Startup" and owner == "C201":
                yield owner, "c201_startup", [block]
            else:
                raise ValueError(f"{atom}:{block.line}: formal block has no registered delivery")


def deliver(output):
    registration = json.loads((FORMAL / "REGISTRATION.json").read_bytes())
    owners = {row["component_id"]: Path(row["folder"]).relative_to("_anechoic_anechoic") / "formal_spec"
              for row in registration["components"]}
    receipts = {}

    def place(owner, name, language, content, sources):
        suffix = {"lean": ".lean", "sql": ".sql", "python": ".py"}[language]
        path = owners[owner] / f"{name}{suffix}"
        key = name if language == "lean" else path.as_posix()
        if key in receipts or (output / path).exists():
            raise ValueError(f"Duplicate delivered formal source {key}")
        target = output / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        receipts[key] = {"component": owner, "path": path.as_posix(), "language": language,
                         "sha256": sha256(content).hexdigest(), "sources": sources}

    for owner, name, parts in formal_sources(registration):
        place(owner, name, parts[0].language, b"".join(part.body for part in parts),
              [{"path": part.source.relative_to(REPO).as_posix(), "section": part.section, "line": part.line,
                "lines": len(part.body.splitlines()), "sha256": sha256(part.body).hexdigest()} for part in parts])
    for owner, directory, names in (
        ("C200", "programmatic-beta-endpoints", ("C200",)),
        ("C218", "programmatic-beta-endpoints", ("C218",)),
        ("C213", "policy-library", ("ModelCompilerManifest", "ModelCompilerRecords", "ModelCompilerSolution")),
    ):
        for name in names:
            source = FORMAL / directory / f"{name}.lean"
            content = source.read_bytes()
            place(owner, name, "lean", content,
                  [{"path": source.relative_to(REPO).as_posix(), "sha256": sha256(content).hexdigest()}])
    trait_imports = "".join(f"import {name.replace('/', '.')}\n"
                            for name in sorted(receipts) if name.startswith("BehaviorTraits/"))
    place("C200", "BehaviorTraits", "lean", trait_imports.encode(), [])
    return receipts, owners


def compiled_dependencies(output):
    roots = [Path(path).resolve() for path in os.environ.get("LEAN_PATH", "").split(os.pathsep) if path]
    if not roots or any(not root.is_dir() for root in roots):
        raise ValueError("Set LEAN_PATH to the prepared Lean dependency directories")
    for index, root in enumerate(roots):
        if root == output or root.is_relative_to(output) or output.is_relative_to(root):
            raise ValueError("Use separate directories for Lean dependencies and delivered packages")
        vendor = output / "dependencies" / str(index)
        for source in sorted(root.rglob("*")):
            if source.is_file() and source.suffix in {".olean", ".private", ".server", ".ir"}:
                target = vendor / source.relative_to(root)
                target.parent.mkdir(parents=True, exist_ok=True)
                copy2(source, target)
        if not vendor.is_dir():
            raise ValueError(f"{root}: no compiled Lean dependencies")
        yield vendor


def compile_delivery(lean, output, receipts, owners):
    modules = {name: row for name, row in receipts.items() if row["language"] == "lean"}
    imports = re.compile(rb"(?m)^\s*(?:(?:public|meta)\s+)*import\s+([A-Za-z0-9_\.]+)")
    dependencies = {}
    for name, row in modules.items():
        code = (output / row["path"]).read_bytes()
        direct = {item.decode().replace(".", "/") for item in imports.findall(code)}
        dependencies[name] = direct & modules.keys()
        # Compiled shared modules already import these Traits. Build the
        # delivered index and its imports before resolving shared modules.
        if name != "BehaviorTraits" and not name.startswith("BehaviorTraits/"):
            dependencies[name].add("BehaviorTraits")
    component_paths = [output / directory for directory in sorted(set(owners.values()))]
    search_path = os.pathsep.join(map(str, [*component_paths, *compiled_dependencies(output)]))
    env = {**os.environ, "LEAN_PATH": search_path}
    for name in TopologicalSorter(dependencies).static_order():
        row = modules[name]
        source = output / row["path"]
        root = output / owners[row["component"]]
        subprocess.run([lean, f"--root={root}", "-DwarningAsError=true",
                        "-o", source.with_suffix(".olean"), source], env=env, check=True)
    (output / "lean-path.txt").write_text(search_path + "\n")
    print(f"PASS {len(modules)} delivered Lean modules", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New output directory for the component package tree")
    parser.add_argument("--lean", type=Path, help="Compile using the prepared dependency roots in LEAN_PATH")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir()
    receipts, owners = deliver(output)
    (output / "formal-sources.json").write_text(json.dumps(receipts, indent=2, sort_keys=True) + "\n")
    if args.lean:
        compile_delivery(args.lean.resolve(), output, receipts, owners)
    print(f"Delivered {len(receipts)} formal sources across {len(owners)} component packages", flush=True)


if __name__ == "__main__":
    main()
