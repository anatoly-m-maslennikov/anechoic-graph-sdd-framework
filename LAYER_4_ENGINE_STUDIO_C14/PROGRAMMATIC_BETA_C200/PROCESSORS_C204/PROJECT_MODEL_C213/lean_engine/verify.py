"""Check the Lean Ontology Engine Lean package and optionally export the Model tree."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


ENGINE = Path(__file__).resolve().parent
MODULES = (
    "lean_edsl",
    "anechoic_abstract_model",
    "project_kinds",
    "anechoic_project_model",
    "relation_catalog",
    "model_manifests",
    "parent_relation_admission",
    "stage2_model",
    "stage2_validation",
    "stage2_manifest_admission",
    "stage2_model_overlay",
    "stage2_model_name_selection",
    "stage2_model_publication",
    "stage2_project_model_build",
    "manifest_source_checks",
    "entity_validation",
    "model_tree",
    "model_ownership_checks",
)
ATOM_SLOT = re.compile(r"^@@ATOM ([^\n]+)@@\n", re.MULTILINE)
ATOM_IMPORT = re.compile(r"^import Anechoic\.Atoms\.AN_S_[0-9]+\n")


def _read_atom_blocks(carrier, lengths):
    prefix, header, body = carrier.read_text().split("---\n", 2)
    if prefix or not re.search(r"^  Status: active$", header, re.MULTILINE):
        raise ValueError(f"Expected an Active Atom: {carrier}")
    _, formal = body.split("\n## Formal Manifest\n\n```lean\n", 1)
    code, _ = formal.split("\n```", 1)
    remaining = code + "\n"
    while match := ATOM_IMPORT.match(remaining):
        remaining = remaining[match.end():]
    blocks = []
    for ordinal, length in enumerate(lengths):
        block, remaining = remaining[:length], remaining[length:]
        if len(block) != length or not block.endswith("\n"):
            raise ValueError(f"Invalid Formal Manifest block boundary: {carrier}")
        blocks.append(block)
        if ordinal + 1 < len(lengths):
            if not remaining.startswith("\n"):
                raise ValueError(f"Missing Formal Manifest block separator: {carrier}")
            remaining = remaining[1:]
    if remaining or not blocks:
        raise ValueError(f"Unexpected content outside Formal Manifest blocks: {carrier}")
    return blocks


def prepare_sources(blueprint, source_root):
    blocks = {}
    carriers = set()
    atoms = source_root / "atoms"
    atoms.mkdir()
    for folder in (Path("."), Path("relations")):
        (source_root / folder).mkdir(exist_ok=True)
        catalog_path = folder / "manifest-evidence.json"
        catalog = json.loads((blueprint / catalog_path).read_text())
        for name, evidence in catalog.items():
            carrier = (blueprint / folder / evidence["carrier"]).resolve()
            if carrier in carriers:
                raise ValueError(f"Duplicate carrier in the Manifest catalog: {carrier}")
            carriers.add(carrier)
            for index, block in enumerate(_read_atom_blocks(carrier, evidence["blocks"])):
                blocks[f"{(folder / name).as_posix()}#{index}"] = block
            local = atoms / carrier.name
            evidence["carrier"] = os.path.relpath(local, source_root / folder)
            local.symlink_to(carrier)
        (source_root / catalog_path).write_text(json.dumps(catalog))
    shutil.copyfile(blueprint / "inventory.json", source_root / "inventory.json")

    def insert_atom(match):
        key = match[1]
        if key not in blocks:
            raise ValueError(f"Missing or duplicate Formal Manifest block: {key}")
        return blocks.pop(key)

    for module in MODULES:
        name = f"{module}.lean"
        template = ENGINE / f"{name}.in"
        target = source_root / name
        if template.is_file():
            target.write_text(ATOM_SLOT.sub(insert_atom, template.read_text()))
        else:
            shutil.copyfile(ENGINE / name, target)
    if blocks:
        raise ValueError(f"Uncompiled Formal Manifest blocks: {', '.join(sorted(blocks))}")
    for suite in SUITES:
        shutil.copyfile(ENGINE / suite, source_root / suite)
SUITES = (
    "entity_validation_checks.lean",
    "generated_validation_checks.lean",
    "stage2_generated_checks.lean",
    "stage2_admission_checks.lean",
    "stage2_overlay_checks.lean",
    "stage2_name_selection_checks.lean",
    "stage2_compiled_overlay_checks.lean",
    "stage2_publication_checks.lean",
)


def verify(blueprint: Path, lean: Path, output: Path | None) -> None:
    for root in (blueprint, ENGINE):
        for line in (root / "SHA256SUMS").read_text().splitlines():
            expected, name = line.split("  ", 1)
            if hashlib.sha256((root / name).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Checksum mismatch: {root / name}")

    with tempfile.TemporaryDirectory() as directory:
        scratch = Path(directory)
        sources = scratch / "sources"
        sources.mkdir()
        prepare_sources(blueprint, sources)
        tree = scratch / "model-tree.json"
        env = os.environ.copy()
        env["LEAN_PATH"] = directory
        env["PATH"] = os.pathsep.join((str(lean.parent), env.get("PATH", "")))
        env.pop("ANECHOIC_MODEL_TREE_OUTPUT", None)
        if output is not None:
            env["ANECHOIC_MODEL_TREE_OUTPUT"] = str(tree)

        subprocess.run([lean, "--version"], check=True, cwd=sources, env=env)
        command = [lean, "-DwarningAsError=true", "-Dlinter.unusedVariables=true"]
        for module in MODULES:
            source = sources / f"{module}.lean"
            subprocess.run(
                [*command, "--root", source.parent, "-o", scratch / f"{source.stem}.olean", source],
                check=True, cwd=sources, env=env,
            )
        for suite in SUITES:
            subprocess.run([*command, suite], check=True, cwd=sources, env=env)
        if output is not None:
            shutil.move(tree, output)
    print("PASS Lean Ontology Engine Lean Model and all Relation Manifests")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lean", type=Path, help="path to the Lean executable")
    parser.add_argument("output", nargs="?", type=Path, help="optional Model tree JSON path")
    parser.add_argument("--blueprint", type=Path, required=True, help="Ontology Blueprint FORMAL_LEAN directory")
    args = parser.parse_args()
    try:
        verify(args.blueprint.resolve(), args.lean.absolute(), args.output.absolute() if args.output is not None else None)
    except subprocess.CalledProcessError as error:
        return error.returncode if error.returncode > 0 else 128 - error.returncode
    except (OSError, ValueError) as error:
        print(f"Verification failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
