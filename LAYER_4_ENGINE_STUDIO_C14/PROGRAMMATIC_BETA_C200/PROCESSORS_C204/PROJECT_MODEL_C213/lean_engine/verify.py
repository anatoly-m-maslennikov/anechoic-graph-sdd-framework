"""Check the Lean Ontology Engine Lean package and optionally export the Model tree."""

import argparse
from collections import Counter
from graphlib import CycleError, TopologicalSorter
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
    "formal_statement_syntax",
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
    "atom_validation_fixtures",
)
ATOM_SLOT = re.compile(r"^@@ATOM ([^\n]+)@@\n", re.MULTILINE)
ATOM_MODULE = re.compile(r"Anechoic\.Atoms\.AN_S_[0-9]+")
STANDARD_MODULE = re.compile(r"(?:Init|Lean|Std)(?:\.[A-Za-z_][A-Za-z0-9_']*)*")
IMPORT_COMMAND = re.compile(r"^[ \t]*(?:(?:public|meta)[ \t]+)*import\b", re.MULTILINE)
LAYERS = (
    "LAYER_1_LEAN_EDSL_C224",
    "LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225",
    "LAYER_3_ANECHOIC_PROJECT_MODEL_C226",
)
ALLOWED_ATOM_IMPORT_LAYERS = ((), (1,), (1, 2, 3))


def _read_atom_formal(carrier, lengths):
    prefix, header, body = carrier.read_text().split("---\n", 2)
    if prefix or not re.search(r"^  Status: active$", header, re.MULTILINE):
        raise ValueError(f"Expected an Active Atom: {carrier}")
    ids = re.findall(r"^Atom ID: AN-S-([0-9]+)$", header, re.MULTILINE)
    if len(ids) != 1:
        raise ValueError(f"Expected one Spec Atom ID: {carrier}")
    _, formal = body.split("\n## Formal Manifest\n\n```lean\n", 1)
    code, _ = formal.split("\n```", 1)
    remaining = code + "\n"
    imports = []
    while remaining.startswith("import "):
        line, _, remaining = remaining.partition("\n")
        imports.append(line.removeprefix("import "))
    if IMPORT_COMMAND.search(remaining):
        raise ValueError(f"{carrier}: imports must use the Formal Manifest header")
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
    return f"Anechoic.Atoms.AN_S_{ids[0]}", imports, blocks


def _check_import_graph(manifests):
    graph = {}
    standard_imports = set()
    for module, (carrier, layer, imports) in manifests.items():
        if len(imports) != len(set(imports)):
            raise ValueError(f"{carrier}: duplicate Manifest import")
        graph[module] = []
        for target in imports:
            if layer == 1 and STANDARD_MODULE.fullmatch(target):
                standard_imports.add(target)
                continue
            if not ATOM_MODULE.fullmatch(target):
                raise ValueError(f"{carrier}: L{layer} does not allow import {target!r}")
            if target not in manifests:
                raise ValueError(f"{carrier}: unknown Manifest import {target}")
            provider_layer = manifests[target][1]
            if provider_layer not in ALLOWED_ATOM_IMPORT_LAYERS[layer - 1]:
                raise ValueError(f"{carrier}: L{layer} cannot import L{provider_layer} Manifest {target}")
            graph[module].append(target)
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as error:
        route = " → ".join(manifests[module][0].name for module in error.args[1])
        raise ValueError(f"Manifest import cycle: {route}") from error
    return standard_imports


def _manifest_module_path(carrier, blueprint_root):
    _, header, body = carrier.read_text().split("---\n", 2)
    template = re.search(r"^  Template: ([a-z][a-z0-9_]*)$", header, re.MULTILINE)
    summary = re.search(r"^## Summary\n+([^\n]+)", body, re.MULTILINE)
    slug = "_".join(re.findall(r"[a-z0-9]+", summary[1].lower())) if summary else ""
    if not template or not slug:
        raise ValueError(f"{carrier}: expected a Template and a Summary that can name a Lean module")
    component = carrier.relative_to(blueprint_root).parents[2]
    return component / f"{template[1]}__{slug}.lean"


def prepare_sources(blueprint, source_root):
    blocks = {}
    carriers = set()
    manifests = {}
    module_paths = {}
    blueprint_root = blueprint.parents[1].resolve()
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
            layer_folder = carrier.relative_to(blueprint_root).parts[0]
            if layer_folder not in LAYERS:
                raise ValueError(f"{carrier}: Manifest must belong to a Blueprint layer")
            module_path = _manifest_module_path(carrier, blueprint_root)
            if module_path in module_paths:
                raise ValueError(f"Manifest Lean path collision at {module_path}: "
                                 f"{module_paths[module_path].name} and {carrier.name}")
            module_paths[module_path] = carrier
            module, imports, declaration_blocks = _read_atom_formal(carrier, evidence["blocks"])
            if module in manifests:
                raise ValueError(f"{carrier}: duplicate Manifest module {module}")
            manifests[module] = carrier, LAYERS.index(layer_folder) + 1, imports
            for index, block in enumerate(declaration_blocks):
                blocks[f"{(folder / name).as_posix()}#{index}"] = block
            local = atoms / carrier.name
            evidence["carrier"] = os.path.relpath(local, source_root / folder)
            local.symlink_to(carrier)
        (source_root / catalog_path).write_text(json.dumps(catalog))
    standard_imports = _check_import_graph(manifests)
    shutil.copyfile(blueprint / "inventory.json", source_root / "inventory.json")

    def insert_atom(match):
        key = match[1]
        if key not in blocks:
            raise ValueError(f"Missing or duplicate Formal Manifest block: {key}")
        return blocks.pop(key)

    import_references = {}
    for module in MODULES:
        name = f"{module}.lean"
        template = ENGINE / f"{name}.in"
        target = source_root / name
        if template.is_file():
            reference = template.read_text()
            if module == "lean_edsl":
                reference = "".join(f"import {library}\n" for library in sorted(standard_imports - {"Lean"})) + reference
            target.write_text(ATOM_SLOT.sub(insert_atom, reference))
            reference_path = source_root.parent / f"{module}.imports.lean"
            reference_path.write_text(reference)
            import_references[target] = reference_path
        else:
            shutil.copyfile(ENGINE / name, target)
    if blocks:
        raise ValueError(f"Uncompiled Formal Manifest blocks: {', '.join(sorted(blocks))}")
    for suite in SUITES:
        shutil.copyfile(ENGINE / suite, source_root / suite)
    return import_references


def _check_generated_imports(lean, source, reference, env):
    expected, actual = (
        Counter(subprocess.check_output([lean, "--deps", path], cwd=source.parent, env=env, text=True).splitlines())
        for path in (reference, source)
    )
    if expected != actual:
        added = ", ".join(sorted((actual - expected).elements())) or "none"
        removed = ", ".join(sorted((expected - actual).elements())) or "none"
        raise ValueError(f"{source.name}: generated Lean imports differ from approved imports "
                         f"(unexpected: {added}; missing: {removed})")


SUITES = (
    "entity_validation_checks.lean",
    "atom_property_matrix_checks.lean",
    "generated_validation_checks.lean",
    "stage2_generated_checks.lean",
    "stage2_admission_checks.lean",
    "stage2_overlay_checks.lean",
    "stage2_name_selection_checks.lean",
    "stage2_compiled_overlay_checks.lean",
    "stage2_publication_checks.lean",
)


def verify(blueprint: Path, lean: Path, output: Path | None, boilerplate_input: Path | None = None) -> None:
    for root in (blueprint, ENGINE):
        for line in (root / "SHA256SUMS").read_text().splitlines():
            expected, name = line.split("  ", 1)
            if hashlib.sha256((root / name).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Checksum mismatch: {root / name}")

    with tempfile.TemporaryDirectory() as directory:
        scratch = Path(directory)
        sources = scratch / "sources"
        sources.mkdir()
        import_references = prepare_sources(blueprint, sources)
        tree = scratch / "model-tree.json"
        env = os.environ.copy()
        env["LEAN_PATH"] = directory
        env["PATH"] = os.pathsep.join((str(lean.parent), env.get("PATH", "")))
        env.pop("ANECHOIC_MODEL_TREE_OUTPUT", None)
        env.pop("ANECHOIC_BOILERPLATE_INPUT", None)
        if boilerplate_input is not None:
            env["ANECHOIC_BOILERPLATE_INPUT"] = str(scratch / "formal-statements.json")
        if output is not None:
            env["ANECHOIC_MODEL_TREE_OUTPUT"] = str(tree)

        subprocess.run([lean, "--version"], check=True, cwd=sources, env=env)
        command = [lean, "-DwarningAsError=true", "-Dlinter.unusedVariables=true"]
        for module in MODULES:
            source = sources / f"{module}.lean"
            if source in import_references:
                _check_generated_imports(lean, source, import_references[source], env)
            subprocess.run(
                [*command, "--root", source.parent, "-o", scratch / f"{source.stem}.olean", source],
                check=True, cwd=sources, env=env,
            )
        for suite in SUITES:
            subprocess.run([*command, suite], check=True, cwd=sources, env=env)
        if output is not None:
            shutil.move(tree, output)
        if boilerplate_input is not None:
            shutil.move(scratch / "formal-statements.json", boilerplate_input)
    print("PASS Lean Ontology Engine Lean Model and all Relation Manifests")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lean", type=Path, help="path to the Lean executable")
    parser.add_argument("output", nargs="?", type=Path, help="optional Model tree JSON path")
    parser.add_argument("--blueprint", type=Path, required=True, help="Ontology Blueprint FORMAL_LEAN directory")
    parser.add_argument("--boilerplate-input", type=Path, help="write parsed statements and compiled Manifest placement")
    args = parser.parse_args()
    try:
        verify(args.blueprint.resolve(), args.lean.absolute(), args.output.absolute() if args.output is not None else None,
               args.boilerplate_input.absolute() if args.boilerplate_input is not None else None)
    except subprocess.CalledProcessError as error:
        return error.returncode if error.returncode > 0 else 128 - error.returncode
    except (OSError, ValueError) as error:
        print(f"Verification failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
