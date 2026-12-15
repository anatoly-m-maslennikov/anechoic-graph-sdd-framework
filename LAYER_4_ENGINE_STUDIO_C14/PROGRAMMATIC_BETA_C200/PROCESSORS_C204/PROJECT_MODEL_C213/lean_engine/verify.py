"""Check the Lean Ontology Engine Lean package and optionally export the Model tree."""

import argparse
from concurrent.futures import ThreadPoolExecutor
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
    "stage2_model_publication",
    "stage2_project_model_build",
    "model_compiler_contract",
    "manifest_source_checks",
    "entity_validation",
    "model_tree",
    "model_ownership_checks",
    "atom_validation_fixtures",
)
STANDARD_MODULE = re.compile(r"(?:Init|Lean|Std)(?:\.[A-Za-z_][A-Za-z0-9_']*)*")
IMPORT_COMMAND = re.compile(r"^[ \t]*(?:(?:public|meta)[ \t]+)*import\b", re.MULTILINE)
LAYERS = (
    "LAYER_1_LEAN_EDSL_C224",
    "LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225",
    "LAYER_3_ANECHOIC_PROJECT_MODEL_C226",
)
ALLOWED_ATOM_IMPORT_LAYERS = ((), (1,), (1, 2, 3))


def _read_atom_formal(carrier):
    prefix, header, body = carrier.read_bytes().split(b"---\n", 2)
    if prefix or not re.search(rb"^  Status: active$", header, re.MULTILINE):
        raise ValueError(f"Expected an Active Atom: {carrier}")
    _, formal = body.split(b"\n## Formal Manifest\n\n```lean\n", 1)
    code, _ = formal.split(b"\n```", 1)
    code += b"\n"
    imports = []
    remaining = code.decode("utf-8")
    while remaining.startswith("import "):
        line, _, remaining = remaining.partition("\n")
        imports.append(line.removeprefix("import "))
    if IMPORT_COMMAND.search(remaining):
        raise ValueError(f"{carrier}: imports must use the Formal Manifest header")
    return imports, code


def _check_import_graph(manifests):
    graph = {}
    for module, (carrier, layer, imports) in manifests.items():
        if len(imports) != len(set(imports)):
            raise ValueError(f"{carrier}: duplicate Manifest import")
        graph[module] = []
        for target in imports:
            if layer == 1 and STANDARD_MODULE.fullmatch(target):
                continue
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
    return graph


def _manifest_module_path(carrier, blueprint_root):
    _, header, body = carrier.read_text().split("---\n", 2)
    template = re.search(r"^  Template: ([a-z][a-z0-9_]*)$", header, re.MULTILINE)
    summary = re.search(r"^## Summary\n+([^\n]+)", body, re.MULTILINE)
    slug = "_".join(re.findall(r"[a-z0-9]+", summary[1].lower())) if summary else ""
    if not template or not slug:
        raise ValueError(f"{carrier}: expected a Template and a Summary that can name a Lean module")
    component = carrier.relative_to(blueprint_root).parents[2]
    return component / f"{template[1]}_{slug}.lean"


def _engine_templates():
    templates = {}
    imports = {}
    for module in MODULES:
        template = ENGINE / f"{module}.lean.in"
        if template.is_file():
            text = template.read_text()
            templates[module] = text
            imports[module] = re.findall(r"^import (LAYER_[^\s]+)$", text, re.MULTILINE)
    return templates, imports


def prepare_sources(blueprint, source_root):
    templates, explicit_imports = _engine_templates()
    bootstrap = {}
    for group in ("project_kinds", "anechoic_project_model"):
        for module in explicit_imports[group]:
            if module in bootstrap:
                raise ValueError(f"Multiple metamodel owners for {module}")
            bootstrap[module] = group
    blueprint_root = blueprint.parents[1].resolve()
    atoms = source_root / "atoms"
    atoms.mkdir()
    manifests = {}
    paths = {}
    engine_imports = {module: [] for module in templates}
    for folder in (Path("."), Path("relations")):
        (source_root / folder).mkdir(exist_ok=True)
        catalog_path = folder / "manifest-evidence.json"
        catalog = json.loads((blueprint / catalog_path).read_text())
        for name, evidence in catalog.items():
            carrier = (blueprint / folder / evidence["carrier"]).resolve()
            path = _manifest_module_path(carrier, blueprint_root)
            layer = LAYERS.index(path.parts[0]) + 1
            module_parts = path.with_suffix("").parts
            if any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", part) for part in module_parts):
                raise ValueError(f"{carrier}: component path is not a Lean module name: {path}")
            module = ".".join(module_parts)
            if module.casefold() in manifests:
                raise ValueError(f"Manifest Lean path collision at {path}")
            imports, code = _read_atom_formal(carrier)
            if layer < 3:
                group = ("lean_edsl", "anechoic_abstract_model")[layer - 1]
            elif folder == Path("relations"):
                group = "relation_catalog"
            else:
                group = bootstrap.get(module, "model_manifests")
            if group not in {"project_kinds", "anechoic_project_model"}:
                engine_imports[group].append(module)
            manifests[module.casefold()] = carrier, layer, imports
            paths[module] = path
            target = source_root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(code)
            local = atoms / path.with_suffix(".md")
            local.parent.mkdir(parents=True, exist_ok=True)
            local.symlink_to(carrier)
            evidence["carrier"] = os.path.relpath(local, source_root / folder)
            evidence["module"] = module
            evidence["source_file"] = path.as_posix()
            evidence["group"] = group
        (source_root / catalog_path).write_text(json.dumps(catalog))
    missing = sorted(set(bootstrap) - paths.keys())
    if missing:
        raise ValueError(f"Engine imports have no Manifest: {', '.join(missing)}")
    graph = _check_import_graph({module: manifests[module.casefold()] for module in paths})
    shutil.copyfile(blueprint / "inventory.json", source_root / "inventory.json")
    (source_root / "engine-imports.json").write_text(json.dumps({
        name: providers + explicit_imports[name] for name, providers in engine_imports.items()
    }))

    for module in MODULES:
        name = f"{module}.lean"
        target = source_root / name
        if module in templates:
            imports = "".join(f"import {dep}\n" for dep in engine_imports[module])
            target.write_text(imports + templates[module])
        else:
            shutil.copyfile(ENGINE / name, target)
    for suite in SUITES:
        shutil.copyfile(ENGINE / suite, source_root / suite)
    return graph, paths


def _compile_module(command, scratch, sources, env, path):
    destination = scratch / path.with_suffix(".olean")
    destination.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([*command, "--root", sources, "-o", destination, sources / path],
                   check=True, cwd=sources, env=env)


def _compile_manifests(command, scratch, sources, env, graph, paths):
    baseline = {name for name, path in paths.items() if path.parts[0] in LAYERS[:2]}
    base = TopologicalSorter({name: imports for name, imports in graph.items() if name in baseline})
    base.prepare()
    with ThreadPoolExecutor(max_workers=3) as pool:
        while base.is_active():
            ready = base.get_ready()
            list(pool.map(lambda name: _compile_module(command, scratch, sources, env, paths[name]), ready))
            base.done(*ready)
    project = {name: [dep for dep in imports if dep not in baseline]
               for name, imports in graph.items() if name not in baseline}
    for name in TopologicalSorter(project).static_order():
        _compile_module(command, scratch, sources, env, paths[name])
    print(f"PASS {len(paths)} independently compiled Manifest modules", flush=True)


SUITES = (
    "entity_validation_checks.lean",
    "atom_property_matrix_checks.lean",
    "generated_validation_checks.lean",
    "ontology_decision_checks.lean",
    "stage2_generated_checks.lean",
    "stage2_admission_checks.lean",
    "stage2_compiled_overlay_checks.lean",
    "stage2_publication_checks.lean",
    "model_compiler_binding_checks.lean",
)


def verify(blueprint: Path, lean: Path, output: Path | None, boilerplate_input: Path | None = None,
           sources_output: Path | None = None) -> None:
    if sources_output is not None and sources_output.exists():
        raise ValueError(f"Manifest export directory already exists: {sources_output}")
    for root in (blueprint, ENGINE):
        for line in (root / "SHA256SUMS").read_text().splitlines():
            expected, name = line.split("  ", 1)
            if hashlib.sha256((root / name).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Checksum mismatch: {root / name}")

    with tempfile.TemporaryDirectory() as directory:
        scratch = Path(directory)
        sources = scratch / "sources"
        sources.mkdir()
        graph, paths = prepare_sources(blueprint, sources)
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
        _compile_manifests(command, scratch, sources, env, graph, paths)
        for module in MODULES:
            _compile_module(command, scratch, sources, env, Path(f"{module}.lean"))
        for suite in SUITES:
            subprocess.run([*command, suite], check=True, cwd=sources, env=env)
        if output is not None:
            shutil.move(tree, output)
        if boilerplate_input is not None:
            shutil.move(scratch / "formal-statements.json", boilerplate_input)
        if sources_output is not None:
            sources_output.mkdir(parents=True)
            for layer in LAYERS:
                shutil.copytree(sources / layer, sources_output / layer)
            (sources_output / "manifest-import-graph.json").write_text(json.dumps(graph, indent=2) + "\n")
    print("PASS Lean Ontology Engine Lean Model and all Relation Manifests")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lean", type=Path, help="path to the Lean executable")
    parser.add_argument("output", nargs="?", type=Path, help="optional Model tree JSON path")
    parser.add_argument("--blueprint", type=Path, required=True, help="Ontology Blueprint FORMAL_LEAN directory")
    parser.add_argument("--boilerplate-input", type=Path, help="write parsed statements and compiled Manifest placement")
    parser.add_argument("--sources-dir", type=Path, help="export verified Manifest sources and imports to a new directory")
    args = parser.parse_args()
    try:
        verify(args.blueprint.resolve(), args.lean.absolute(), args.output.absolute() if args.output is not None else None,
               args.boilerplate_input.absolute() if args.boilerplate_input is not None else None,
               args.sources_dir.absolute() if args.sources_dir is not None else None)
    except subprocess.CalledProcessError as error:
        return error.returncode if error.returncode > 0 else 128 - error.returncode
    except (OSError, ValueError) as error:
        print(f"Verification failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
