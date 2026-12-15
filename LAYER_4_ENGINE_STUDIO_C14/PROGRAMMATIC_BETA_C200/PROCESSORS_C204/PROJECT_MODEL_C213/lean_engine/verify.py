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
ALLOWED_ATOM_IMPORT_LAYERS = ((), (1, 2), (2, 3))
RELATION_TEMPLATES = {"relation_manifest", "derived_relation_manifest"}


class ManifestCompilerFailure(ValueError):
    def __init__(self, source: Path, phase: str, diagnostic: str):
        self.source = source
        self.phase = phase
        self.diagnostic = diagnostic
        super().__init__(f"{source}: compiler failure during {phase}: {diagnostic}")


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
    rejected = {}
    for module, (carrier, layer, imports) in manifests.items():
        dependencies = []
        try:
            if len(imports) != len(set(imports)):
                raise ValueError("duplicate Manifest import")
            for target in imports:
                if layer == 1 and STANDARD_MODULE.fullmatch(target):
                    continue
                if target not in manifests:
                    raise ValueError(f"unknown Manifest import {target}")
                provider_layer = manifests[target][1]
                if provider_layer not in ALLOWED_ATOM_IMPORT_LAYERS[layer - 1]:
                    raise ValueError(f"L{layer} cannot import L{provider_layer} Manifest {target}")
                dependencies.append(target)
        except ValueError as error:
            if layer < 3:
                raise ValueError(f"{carrier}: {error}") from error
            rejected[module] = str(error)
            dependencies.clear()
        graph[module] = dependencies
    return graph, rejected


def _manifest_module_path(carrier, blueprint_root):
    _, header, body = carrier.read_text().split("---\n", 2)
    template = re.search(r"^  Template: ([a-z][a-z0-9_]*)$", header, re.MULTILINE)
    summary = re.search(r"^## Summary\n+([^\n]+)", body, re.MULTILINE)
    slug = "_".join(re.findall(r"[a-z0-9]+", summary[1].lower())) if summary else ""
    if not template or not slug:
        raise ValueError(f"{carrier}: expected a Template and a Summary that can name a Lean module")
    component = carrier.relative_to(blueprint_root).parents[2]
    return component / f"{template[1]}_{slug}.lean", template[1]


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


def _carrier_annotations(blueprint):
    annotations = {}
    for directory in (blueprint, blueprint / "relations"):
        path = directory / "manifest-evidence.json"
        if not path.is_file():
            continue
        for name, evidence in json.loads(path.read_text()).items():
            carrier = (directory / evidence["carrier"]).resolve()
            if carrier in annotations:
                raise ValueError(f"{carrier}: multiple Manifest annotations")
            annotations[carrier] = name, evidence
    return annotations


def _active_carriers(blueprint_root):
    def fail_discovery(error):
        raise error

    for layer, name in enumerate(LAYERS, 1):
        for folder, directories, files in (blueprint_root / name).walk(on_error=fail_discovery):
            directories[:] = sorted(child for child in directories if not child.startswith("."))
            if folder.parent.name != "_ONT":
                continue
            for filename in sorted(files):
                path = folder / filename
                if path.suffix != ".md":
                    continue
                if path.is_symlink():
                    raise ValueError(f"{path}: expected a regular Ontology Atom carrier")
                prefix, *parts = path.read_bytes().split(b"---\n", 2)
                status = re.search(rb"^  Status: ([a-z_]+)$", parts[0], re.MULTILINE) if len(parts) == 2 else None
                if prefix or status is None:
                    raise ValueError(f"{path}: missing Atom Header or revision Status")
                if status[1] == b"active":
                    yield path, layer


def prepare_sources(blueprint, source_root):
    blueprint_root = blueprint.parents[1].resolve()
    atoms = source_root / "atoms"
    atoms.mkdir()
    manifests = {}
    paths = {}
    catalogs = {Path("."): {}, Path("relations"): {}}
    rejected = {}
    annotations = _carrier_annotations(blueprint)
    for folder in catalogs:
        (source_root / folder).mkdir(exist_ok=True)
    for carrier, layer in _active_carriers(blueprint_root):
        path, template = _manifest_module_path(carrier, blueprint_root)
        folder = Path("relations") if template in RELATION_TEMPLATES else Path(".")
        module_parts = path.with_suffix("").parts
        if any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", part) for part in module_parts):
            raise ValueError(f"{carrier}: component path is not a Lean module name: {path}")
        module = ".".join(module_parts)
        if module.casefold() in paths:
            raise ValueError(f"Manifest Lean path collision at {path}")
        paths[module.casefold()] = path
        slug = path.stem.removeprefix(template + "_")
        label = slug if folder.name == "relations" else slug.replace("_", "-")
        name, evidence = annotations.get(carrier, (f"{label}.md", {"template": template}))
        allowed_templates = {template, "manifest"} if template == "model_manifest" else {template}
        if evidence["template"] not in allowed_templates:
            raise ValueError(f"{carrier}: Manifest annotation disagrees with the Atom Template")
        if name in catalogs[folder]:
            raise ValueError(f"{carrier}: duplicate Manifest evidence path {folder / name}")
        try:
            imports, code = _read_atom_formal(carrier)
        except ValueError as error:
            if layer < 3:
                raise
            rejected[module] = f"invalid Formal Manifest: {error}"
            imports = []
        else:
            target = source_root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(code)
        manifests[module] = carrier, layer, imports
        local = atoms / path.with_suffix(".md")
        local.parent.mkdir(parents=True, exist_ok=True)
        local.symlink_to(carrier)
        catalogs[folder][name] = evidence | {
            "carrier": os.path.relpath(local, source_root / folder),
            "module": module,
            "source_file": path.as_posix(),
        }
    graph, import_errors = _check_import_graph(manifests)
    return catalogs, manifests, graph, rejected | import_errors


def _assemble_package(source_root, catalogs, accepted):
    templates, explicit_imports = _engine_templates()
    bootstrap = {}
    for group in ("project_kinds", "anechoic_project_model"):
        for module in explicit_imports[group]:
            if module in bootstrap:
                raise ValueError(f"Multiple metamodel owners for {module}")
            bootstrap[module] = group
    missing = sorted(set(bootstrap) - accepted)
    if missing:
        raise ValueError(f"Canonical Model requires skipped or missing Manifests: {', '.join(missing)}")
    engine_imports = {module: [] for module in templates}
    for folder, catalog in catalogs.items():
        retained = {}
        for name, evidence in catalog.items():
            module = evidence["module"]
            path = Path(evidence["source_file"])
            if module not in accepted:
                (source_root / path).unlink(missing_ok=True)
                (source_root / folder / evidence["carrier"]).unlink()
                continue
            if path.parts[0] in LAYERS[:2]:
                group = ("lean_edsl", "anechoic_abstract_model")[LAYERS.index(path.parts[0])]
            elif folder == Path("relations"):
                group = "relation_catalog"
            else:
                group = bootstrap.get(module, "model_manifests")
            if module not in bootstrap:
                engine_imports[group].append(module)
            retained[name] = evidence | {"group": group}
        (source_root / folder / "manifest-evidence.json").write_text(json.dumps(retained))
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


def _compile_module(command, scratch, sources, env, path):
    destination = scratch / path.with_suffix(".olean")
    destination.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([*command, "--root", sources, "-o", destination, sources / path],
                   check=True, cwd=sources, env=env)


def _prepare_manifest_driver(command, scratch, sources, env):
    driver = Path("canonical_manifest_driver.lean")
    shutil.copyfile(ENGINE / driver, sources / driver)
    _compile_module(command, scratch, sources, env, driver)
    runner = sources / "run_canonical_manifest.lean"
    runner.write_text("import canonical_manifest_driver\n")
    return runner


def _compile_project_manifest(command, runner, scratch, sources, env, module, path) -> str | None:
    source = sources / path
    destination = scratch / path.with_suffix(".olean")
    outcome = destination.with_suffix(".outcome.json")
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        raise ManifestCompilerFailure(source, "write_module", str(error)) from error
    try:
        result = subprocess.run([*command, "--run", runner, module, source, destination, outcome],
                                cwd=sources, env=env, capture_output=True, text=True)
    except OSError as error:
        raise ManifestCompilerFailure(source, "run_compiler", str(error)) from error
    if result.returncode:
        diagnostic = "\n".join(stream.strip() for stream in (result.stdout, result.stderr) if stream.strip())
        raise ManifestCompilerFailure(source, "run_compiler",
                                      f"Lean exited {result.returncode}\n{diagnostic}".rstrip())
    try:
        receipt = json.loads(outcome.read_text())
    except (OSError, ValueError) as error:
        raise ManifestCompilerFailure(source, "read_outcome", str(error)) from error
    match receipt:
        case {"status": "compiled"} if destination.is_file() and destination.stat().st_size > 0:
            return None
        case {"status": "manifest_rejected", "diagnostic": str(diagnostic)} if (
            diagnostic.strip() and not destination.exists()
        ):
            return diagnostic.rstrip()
        case {"status": "compiler_failure", "phase": str(phase), "diagnostic": str(diagnostic)}:
            raise ManifestCompilerFailure(source, phase, diagnostic.rstrip())
        case _:
            raise ManifestCompilerFailure(source, "read_outcome", "Invalid Lean outcome or missing compiled module")


def _compile_manifests(command, scratch, sources, env, graph, paths, manifests, rejected):
    baseline = {name for name, (_, layer, _) in manifests.items() if layer < 3}
    base = TopologicalSorter({name: imports for name, imports in graph.items() if name in baseline})
    try:
        base.prepare()
    except CycleError as error:
        route = " → ".join(error.args[1])
        raise ValueError(f"Foundation Manifest import cycle: {route}") from error
    with ThreadPoolExecutor(max_workers=3) as pool:
        while base.is_active():
            ready = base.get_ready()
            list(pool.map(lambda name: _compile_module(command, scratch, sources, env, paths[name]), ready))
            base.done(*ready)
    project = {name: [dep for dep in imports if dep not in baseline]
               for name, imports in graph.items() if name not in baseline}
    try:
        runner = _prepare_manifest_driver(command, scratch, sources, env) if project else None
        sorter = TopologicalSorter(project)
        try:
            sorter.prepare()
        except CycleError:
            # Independent branches can still compile.
            pass
        accepted = set(baseline)
        while ready := sorter.get_ready():
            for name in sorted(ready):
                if name in rejected:
                    continue
                if blocked := [dep for dep in project[name] if dep not in accepted]:
                    rejected[name] = f"imports skipped Manifests: {', '.join(blocked)}"
                    continue
                diagnostic = _compile_project_manifest(command, runner, scratch, sources, env, name, paths[name])
                if diagnostic is not None:
                    rejected[name] = diagnostic
                else:
                    accepted.add(name)
            sorter.done(*ready)
        for name in sorted(project.keys() - accepted - rejected.keys()):
            waiting = ", ".join(dep for dep in project[name] if dep not in accepted)
            rejected[name] = f"import cycle or dependency on a cycle; waiting on {waiting}"
    finally:
        for name, detail in sorted(rejected.items()):
            print(f"WARNING: skipped {manifests[name][0]} ({name}): {detail}", file=sys.stderr, flush=True)
    if not accepted - baseline:
        raise ValueError("No Canonical L3 Manifest compiled successfully")
    print(f"PASS {len(accepted)} independently compiled Manifest modules ({len(rejected)} skipped)", flush=True)
    return accepted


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
        catalogs, manifests, graph, rejected = prepare_sources(blueprint, sources)
        paths = {evidence["module"]: Path(evidence["source_file"])
                 for catalog in catalogs.values() for evidence in catalog.values()}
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
        accepted = _compile_manifests(command, scratch, sources, env, graph, paths, manifests, rejected)
        _assemble_package(sources, catalogs, accepted)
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
                if (sources / layer).exists():
                    shutil.copytree(sources / layer, sources_output / layer)
            retained_graph = {name: imports for name, imports in graph.items() if name in accepted}
            (sources_output / "manifest-import-graph.json").write_text(json.dumps(retained_graph, indent=2) + "\n")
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
