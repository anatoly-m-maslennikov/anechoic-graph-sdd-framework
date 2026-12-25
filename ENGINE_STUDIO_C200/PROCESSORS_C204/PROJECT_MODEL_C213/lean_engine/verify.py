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
from time import monotonic

from model_build_receipt import record_model_build, require_model_build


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
    "manifest_build",
    "stage2_manifest_admission",
    "stage2_model_publication",
    "stage2_project_model_build",
    "model_compiler_contract",
    "manifest_source_checks",
    "entity_validation",
    "C213",
    "model_tree",
    "model_ownership_checks",
    "project_model_export",
    "atom_validation_fixtures",
)
STANDARD_MODULE = re.compile(
    r"(?:Init|Lean|Std)(?:\.[A-Za-z_][A-Za-z0-9_']*)*"
)
IMPORT_COMMAND = re.compile(
    r"^[ \t]*(?:(?:public|meta)[ \t]+)*import\b", re.MULTILINE
)
LAYERS = (
    "LAYER_1_LEAN_EDSL_C224",
    "LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225",
    "LAYER_3_ANECHOIC_PROJECT_MODEL_C226",
)
ALLOWED_ATOM_IMPORT_LAYERS = ((), (1, 2), (2, 3))
RELATION_TEMPLATES = {"relation_declaration", "derived_relation_declaration"}


class ManifestCompilerFailure(ValueError):
    def __init__(self, source: Path, phase: str, diagnostic: str):
        self.source = source
        self.phase = phase
        self.diagnostic = diagnostic
        super().__init__(
            f"{source}: compiler failure during {phase}: {diagnostic}"
        )


def _read_atom_formal(carrier):
    prefix, header, body = carrier.read_bytes().split(b"---\n", 2)
    if prefix or not re.search(rb"^  Status: active$", header, re.MULTILINE):
        raise ValueError(f"Expected an Active Atom: {carrier}")
    _, formal = body.split(b"\n## Formal Declaration\n\n```lean\n", 1)
    code, _ = formal.split(b"\n```", 1)
    code += b"\n"
    imports = []
    remaining = code.decode("utf-8")
    while remaining.startswith("import "):
        line, _, remaining = remaining.partition("\n")
        imports.append(line.removeprefix("import "))
    if IMPORT_COMMAND.search(remaining):
        raise ValueError(
            f"{carrier}: imports must use the Formal Declaration header"
        )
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
                    raise ValueError(
                        f"L{layer} cannot import L{provider_layer} Manifest {target}"
                    )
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
    template = re.search(
        r"^  Template: ([a-z][a-z0-9_]*)$", header, re.MULTILINE
    )
    summary = re.search(r"^## Summary\n+([^\n]+)", body, re.MULTILINE)
    slug = (
        "_".join(re.findall(r"[a-z0-9]+", summary[1].lower()))
        if summary
        else ""
    )
    if not template or not slug:
        raise ValueError(
            f"{carrier}: expected a Template and a Summary that can name a Lean module"
        )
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
            imports[module] = re.findall(
                r"^import (LAYER_[^\s]+)$", text, re.MULTILINE
            )
    return templates, imports


def _carrier_annotations(blueprint):
    annotations = {}
    for directory in (blueprint, blueprint / "relations"):
        path = directory / "declaration-evidence.json"
        if not path.is_file():
            continue
        try:
            evidence_by_name = json.loads(path.read_text())
        except (OSError, ValueError) as error:
            raise ValueError(
                f"Cannot read Manifest annotations at {path}: {error}"
            ) from error
        for name, evidence in evidence_by_name.items():
            carrier = (directory / evidence["carrier"]).resolve()
            if carrier in annotations:
                raise ValueError(f"{carrier}: multiple Manifest annotations")
            annotations[carrier] = name, evidence
    return annotations


def _active_carriers(blueprint_root):
    def fail_discovery(error):
        raise error

    for layer, name in enumerate(LAYERS, 1):
        for folder, directories, files in (blueprint_root / name).walk(
            on_error=fail_discovery
        ):
            directories[:] = sorted(
                child for child in directories if not child.startswith(".")
            )
            if folder.parent.name != "_ONT":
                continue
            for filename in sorted(files):
                path = folder / filename
                if path.suffix != ".md":
                    continue
                if path.is_symlink():
                    raise ValueError(
                        f"{path}: expected a regular Ontology Atom carrier"
                    )
                prefix, *parts = path.read_bytes().split(b"---\n", 2)
                status = (
                    re.search(
                        rb"^  Status: ([a-z_]+)$", parts[0], re.MULTILINE
                    )
                    if len(parts) == 2
                    else None
                )
                if prefix or status is None:
                    raise ValueError(
                        f"{path}: missing Atom Header or revision Status"
                    )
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
        folder = (
            Path("relations") if template in RELATION_TEMPLATES else Path(".")
        )
        module_parts = path.with_suffix("").parts
        if any(
            not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", part)
            for part in module_parts
        ):
            raise ValueError(
                f"{carrier}: component path is not a Lean module name: {path}"
            )
        module = ".".join(module_parts)
        if module.casefold() in paths:
            raise ValueError(f"Manifest Lean path collision at {path}")
        paths[module.casefold()] = path
        slug = path.stem.removeprefix(template + "_")
        label = slug if folder.name == "relations" else slug.replace("_", "-")
        name, evidence = annotations.get(
            carrier, (f"{label}.md", {"template": template})
        )
        allowed_templates = (
            {template, "declaration"}
            if template == "model_declaration"
            else {template}
        )
        if evidence["template"] not in allowed_templates:
            raise ValueError(
                f"{carrier}: Manifest annotation disagrees with the Atom Template"
            )
        if name in catalogs[folder]:
            raise ValueError(
                f"{carrier}: duplicate Manifest evidence path {folder / name}"
            )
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


def _bootstrap_owners(explicit_imports, accepted):
    bootstrap = {}
    for group in ("project_kinds", "anechoic_project_model"):
        for module in explicit_imports[group]:
            if module in bootstrap:
                raise ValueError(f"Multiple metamodel owners for {module}")
            bootstrap[module] = group
    missing = sorted(set(bootstrap) - accepted)
    if missing:
        raise ValueError(
            f"Canonical Model requires skipped or missing Manifests: {', '.join(missing)}"
        )
    return bootstrap


def _assemble_package(source_root, catalogs, accepted):
    templates, explicit_imports = _engine_templates()
    bootstrap = _bootstrap_owners(explicit_imports, accepted)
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
                group = ("lean_edsl", "anechoic_abstract_model")[
                    LAYERS.index(path.parts[0])
                ]
            elif folder == Path("relations"):
                group = "relation_catalog"
            else:
                group = bootstrap.get(module, "model_manifests")
            if module not in bootstrap:
                engine_imports[group].append(module)
            retained[name] = evidence | {"group": group}
        (source_root / folder / "manifest-evidence.json").write_text(
            json.dumps(retained)
        )
    (source_root / "engine-imports.json").write_text(
        json.dumps(
            {
                name: providers + explicit_imports[name]
                for name, providers in engine_imports.items()
            }
        )
    )

    for module in MODULES:
        name = f"{module}.lean"
        target = source_root / name
        if module in templates:
            imports = "".join(
                f"import {dep}\n" for dep in engine_imports[module]
            )
            target.write_text(imports + templates[module])
        else:
            shutil.copyfile(ENGINE / name, target)
    for suite in (*SUITES, "stage2_overlay_compile_driver.lean"):
        shutil.copyfile(ENGINE / suite, source_root / suite)


def _compile_module(command, scratch, sources, env, path):
    destination = scratch / path.with_suffix(".olean")
    destination.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [*command, "--root", sources, "-o", destination, sources / path],
        check=True,
        cwd=sources,
        env=env,
    )


def _prepare_manifest_driver(command, scratch, sources, env):
    for name in ("canonical_manifest_driver.lean", "manifest_build.lean"):
        module = Path(name)
        shutil.copyfile(ENGINE / module, sources / module)
        _compile_module(command, scratch, sources, env, module)
    runner = sources / "run_canonical_manifest.lean"
    runner.write_text(
        "import canonical_manifest_driver\n"
        "unsafe def main (args : List String) : IO Unit :=\n"
        "  canonical_manifest_main args\n"
    )
    batch = sources / "run_manifest_batch.lean"
    shutil.copyfile(ENGINE / batch.name, batch)
    return batch


def _report_manifest_debug(debug, scratch):
    scratch_root = scratch.resolve()
    for item in debug:
        if not isinstance(item, dict):
            continue
        event = dict(item)
        if isinstance(receipt := event.pop("diagnostic_receipt", None), str):
            try:
                path = Path(receipt).resolve(strict=True)
                if not path.is_relative_to(scratch_root):
                    raise ValueError("child diagnostic outside batch scratch directory")
                event["child_diagnostic"] = json.loads(path.read_text())
            except (OSError, ValueError) as error:
                event["child_diagnostic_error"] = str(error)
        print(f"C213 debug: {json.dumps(event, sort_keys=True)}", file=sys.stderr)


def _compile_manifest_batch(
    command, runner, scratch, sources, env, basis, entries
):
    request = scratch / "manifest-batch.json"
    response = scratch / "manifest-batch.result.json"
    request.write_text(json.dumps({"basis": basis, "entries": entries}))
    response.unlink(missing_ok=True)
    try:
        result = subprocess.run(
            [*command, "--run", runner, request, response, scratch],
            cwd=sources,
            env=env,
            capture_output=True,
            text=True,
        )
    except OSError as error:
        raise ManifestCompilerFailure(
            runner, "run_compiler", str(error)
        ) from error
    if result.returncode:
        diagnostic = "\n".join(
            stream.strip()
            for stream in (result.stdout, result.stderr)
            if stream.strip()
        )
        raise ManifestCompilerFailure(
            runner,
            "run_compiler",
            f"Lean exited {result.returncode}\n{diagnostic}".rstrip(),
        )
    try:
        receipt = json.loads(response.read_text())
    except (OSError, ValueError) as error:
        raise ManifestCompilerFailure(
            runner, "read_outcome", str(error)
        ) from error
    match receipt:
        case {
            "accepted": list(accepted),
            "skipped": list(skipped),
            "stopped": stopped,
            "debug": list(debug),
        }:
            _report_manifest_debug(debug, scratch)
            return (
                accepted,
                {item["module"]: item["diagnostic"] for item in skipped},
                stopped,
            )
        case _:
            raise ManifestCompilerFailure(
                runner, "read_outcome", "Invalid Lean batch outcome"
            )


def _manifest_dependencies(module, carrier, imports):
    return {
        "source": {"path": str(carrier), "atom_ref": None},
        "module_name": module,
        "imports": imports,
        "parent": None,
    }


def _compile_manifests(
    command, scratch, sources, env, graph, paths, manifests, rejected
):
    baseline = {name for name, (_, layer, _) in manifests.items() if layer < 3}
    base = TopologicalSorter(
        {name: imports for name, imports in graph.items() if name in baseline}
    )
    try:
        base.prepare()
    except CycleError as error:
        route = " → ".join(error.args[1])
        raise ValueError(
            f"Foundation Manifest import cycle: {route}"
        ) from error
    with ThreadPoolExecutor(max_workers=3) as pool:
        while base.is_active():
            ready = base.get_ready()
            list(
                pool.map(
                    lambda name: _compile_module(
                        command, scratch, sources, env, paths[name]
                    ),
                    ready,
                )
            )
            base.done(*ready)
    basis = [
        _manifest_dependencies(name, manifests[name][0], graph[name])
        for name in sorted(baseline)
    ]
    entries = [
        {
            "dependencies": _manifest_dependencies(
                name, manifests[name][0], graph[name]
            ),
            "file": paths[name].as_posix(),
            "ready": name not in rejected,
        }
        for name in sorted(graph.keys() - baseline)
    ]
    try:
        runner = _prepare_manifest_driver(command, scratch, sources, env)
        accepted, skipped, stopped = _compile_manifest_batch(
            command, runner, scratch, sources, env, basis, entries
        )
        rejected.update(skipped)
        if stopped is not None:
            raise ManifestCompilerFailure(
                Path(stopped["source"]),
                stopped["phase"],
                stopped["diagnostic"],
            )
    finally:
        for name, detail in sorted(rejected.items()):
            print(
                f"WARNING: skipped {manifests[name][0]} ({name}): {detail}",
                file=sys.stderr,
                flush=True,
            )
    if not accepted:
        raise ValueError("No Canonical L3 Manifest compiled successfully")
    baseline.update(accepted)
    print(
        f"PASS {len(baseline)} admitted Manifest modules ({len(rejected)} skipped)",
        flush=True,
    )
    return baseline


SUITES = (
    "entity_validation_checks.lean",
    "atom_property_matrix_checks.lean",
    "generated_validation_checks.lean",
    "ontology_decision_checks.lean",
    "stage2_generated_checks.lean",
    "stage2_admission_checks.lean",
    "stage2_compiled_overlay_checks.lean",
    "stage2_project_export_checks.lean",
    "stage2_publication_checks.lean",
    "model_compiler_binding_checks.lean",
)


def _export_manifest_sources(sources, destination):
    for layer in LAYERS:
        for source in sorted((sources / layer).rglob("*.lean")):
            target = destination / source.relative_to(sources)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)


def _check_delivery_directory(destination):
    if not destination.is_dir():
        raise ValueError(
            f"Ontology delivery requires an existing Component directory: {destination}"
        )
    for name in (*LAYERS, ".lean-build"):
        path = destination / name
        if path.exists() or path.is_symlink():
            raise ValueError(f"Ontology delivery path already exists: {path}")


def export_ontology_delivery(sources, compiled, destination, retained_graph):
    _check_delivery_directory(destination)
    with tempfile.TemporaryDirectory(
        dir=destination, prefix=".delivery-"
    ) as directory:
        stage = Path(directory)
        _export_manifest_sources(sources, stage)
        build = stage / ".lean-build"
        shutil.copytree(
            compiled, build, ignore=shutil.ignore_patterns("sources", "*.json")
        )
        (build / "manifest-import-graph.json").write_text(
            json.dumps(retained_graph, indent=2) + "\n"
        )
        _check_delivery_directory(destination)
        for name in (*LAYERS, ".lean-build"):
            if (stage / name).exists():
                (stage / name).rename(destination / name)


def check_source_rosters(blueprint):
    for root in (blueprint, ENGINE):
        for line in (root / "SHA256SUMS").read_text().splitlines():
            expected, name = line.split("  ", 1)
            if (
                hashlib.sha256((root / name).read_bytes()).hexdigest()
                != expected
            ):
                raise ValueError(f"Checksum mismatch: {root / name}")


def _require_complete_manifest_roster(manifests, admitted, rejected):
    expected = set(manifests)
    missing = sorted(expected - admitted)
    unexpected = sorted(admitted - expected)
    if not expected or missing or unexpected or rejected:
        details = []
        if not expected:
            details.append("empty required roster")
        if missing:
            details.append(f"missing: {', '.join(missing)}")
        if unexpected:
            details.append(f"unexpected: {', '.join(unexpected)}")
        if rejected:
            details.append(f"rejected: {', '.join(sorted(rejected))}")
        raise ValueError(
            "Incomplete Active Canonical Manifest roster; " + "; ".join(details)
        )


def rebuild_with_verified_imports(blueprint, lean, output, model, package):
    """Elaborate the Model compiler again; reuse only verified canonical modules."""
    check_source_rosters(blueprint)
    version = subprocess.check_output([lean, "--version"], text=True).strip()
    receipt = require_model_build(model, package, version)
    with tempfile.TemporaryDirectory() as directory:
        sources = Path(directory)
        catalogs, manifests, _, rejected = prepare_sources(blueprint, sources)
        compiled = {
            path.relative_to(package)
            .with_suffix("")
            .as_posix()
            .replace("/", ".")
            for layer in LAYERS
            for path in (package / layer).rglob("*.olean")
        }
        _require_complete_manifest_roster(manifests, compiled, rejected)
        _assemble_package(sources, catalogs, compiled)
        candidate = sources / "rebuilt.json"
        environment = {
            **os.environ,
            "LEAN_PATH": str(package),
            "ANECHOIC_MODEL_TREE_OUTPUT": str(candidate),
        }
        environment.pop("ANECHOIC_BOILERPLATE_INPUT", None)
        subprocess.run(
            [
                lean,
                "-DwarningAsError=true",
                "-Dlinter.unusedVariables=true",
                "model_ownership_checks.lean",
            ],
            cwd=sources,
            env=environment,
            check=True,
        )
        rebuilt = candidate.read_bytes()
        if hashlib.sha256(rebuilt).hexdigest() != receipt["model_json_sha256"]:
            raise ValueError(
                "Rebuilt Model differs from the admitted extension-free basis"
            )
        with output.open("xb") as stream:
            stream.write(rebuilt)


def _check_export_destinations(
    sources_output, package_output, delivery_output
):
    if sources_output is not None and sources_output.exists():
        raise ValueError(
            f"Manifest export directory already exists: {sources_output}"
        )
    if package_output is not None and package_output.exists():
        raise ValueError(
            f"Model package export directory already exists: {package_output}"
        )
    if delivery_output is not None:
        _check_delivery_directory(delivery_output)


def _publish_compiler_exports(tree, output, statements, boilerplate_input):
    try:
        if output is not None:
            shutil.move(tree, output)
        if boilerplate_input is not None:
            shutil.move(statements, boilerplate_input)
    except OSError as error:
        raise ValueError(
            f"Cannot publish C213 compiler exports: {error}"
        ) from error


def verify(
    blueprint: Path,
    lean: Path,
    output: Path | None,
    boilerplate_input: Path | None = None,
    sources_output: Path | None = None,
    package_output: Path | None = None,
    delivery_output: Path | None = None,
    *,
    compile_only: bool = False,
) -> None:
    _check_export_destinations(sources_output, package_output, delivery_output)
    check_source_rosters(blueprint)

    with tempfile.TemporaryDirectory() as directory:
        scratch = Path(directory)
        sources = scratch / "sources"
        sources.mkdir()
        catalogs, manifests, graph, rejected = prepare_sources(
            blueprint, sources
        )
        paths = {
            evidence["module"]: Path(evidence["source_file"])
            for catalog in catalogs.values()
            for evidence in catalog.values()
        }
        tree = scratch / "model-tree.json"
        statements = scratch / "formal-statements.json"
        env = os.environ.copy()
        env["LEAN_PATH"] = directory
        env["PATH"] = os.pathsep.join((str(lean.parent), env.get("PATH", "")))
        env.pop("ANECHOIC_MODEL_TREE_OUTPUT", None)
        env.pop("ANECHOIC_BOILERPLATE_INPUT", None)
        if boilerplate_input is not None:
            env["ANECHOIC_BOILERPLATE_INPUT"] = str(statements)
        if output is not None:
            env["ANECHOIC_MODEL_TREE_OUTPUT"] = str(tree)

        version = subprocess.run(
            [lean, "--version"],
            check=True,
            cwd=sources,
            env=env,
            stdout=subprocess.PIPE,
            text=True,
        ).stdout.strip()
        print(version, flush=True)
        command = [
            lean,
            "-DwarningAsError=true",
            "-Dlinter.unusedVariables=true",
        ]
        accepted = _compile_manifests(
            command, scratch, sources, env, graph, paths, manifests, rejected
        )
        _require_complete_manifest_roster(manifests, accepted, rejected)
        _assemble_package(sources, catalogs, accepted)
        for module in MODULES:
            _compile_module(
                command, scratch, sources, env, Path(f"{module}.lean")
            )
        for suite in () if compile_only else SUITES:
            print(f"RUN C213 {suite}", flush=True)
            started = monotonic()
            subprocess.run([*command, suite], check=True, cwd=sources, env=env)
            print(
                f"DONE C213 {suite} ({monotonic() - started:.1f}s)", flush=True
            )
        _publish_compiler_exports(tree, output, statements, boilerplate_input)
        retained_graph = {
            name: imports
            for name, imports in graph.items()
            if name in accepted
        }
        if sources_output is not None:
            sources_output.mkdir(parents=True)
            _export_manifest_sources(sources, sources_output)
            (sources_output / "manifest-import-graph.json").write_text(
                json.dumps(retained_graph, indent=2) + "\n"
            )
        if package_output is not None:
            shutil.copytree(
                scratch,
                package_output,
                ignore=shutil.ignore_patterns("sources", "*.json"),
            )
            if output is not None:
                record_model_build(output, package_output, version)
        if delivery_output is not None:
            export_ontology_delivery(
                sources, scratch, delivery_output, retained_graph
            )
    if compile_only:
        print(
            "PASS Lean Model and Manifest compilation (standalone regression suites not run)"
        )
    else:
        print(
            "PASS Lean Ontology Engine Lean Model and all Relation Manifests"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lean", type=Path, help="path to the Lean executable")
    parser.add_argument(
        "output", nargs="?", type=Path, help="optional Model tree JSON path"
    )
    parser.add_argument(
        "--blueprint",
        type=Path,
        required=True,
        help="Ontology Blueprint FORMAL_LEAN directory",
    )
    parser.add_argument(
        "--boilerplate-input",
        type=Path,
        help="write parsed statements and compiled Manifest placement",
    )
    parser.add_argument(
        "--sources-dir",
        type=Path,
        help="export verified Manifest sources and imports to a new directory",
    )
    parser.add_argument(
        "--package-dir",
        type=Path,
        help="export the verified compiled Model to a new directory",
    )
    parser.add_argument(
        "--delivery-dir",
        type=Path,
        help="deliver the Lean layers into an existing Component directory",
    )
    parser.add_argument(
        "--compile-only",
        action="store_true",
        help="compile the Model and Manifests without running standalone regression suites",
    )
    parser.add_argument(
        "--verified-imports",
        type=Path,
        nargs=2,
        metavar=("MODEL", "PACKAGE"),
        help="rebuild the Model with verified, unchanged canonical Lean imports",
    )
    args = parser.parse_args()
    try:
        if args.verified_imports is not None:
            if args.output is None or any(
                (
                    args.package_dir,
                    args.sources_dir,
                    args.delivery_dir,
                    args.boilerplate_input,
                )
            ):
                raise ValueError(
                    "Verified-imports mode only exports a rebuilt Model"
                )
            rebuild_with_verified_imports(
                args.blueprint.resolve(),
                args.lean.absolute(),
                args.output.absolute(),
                *(path.resolve(strict=True) for path in args.verified_imports),
            )
            return 0
        verify(
            args.blueprint.resolve(),
            args.lean.absolute(),
            args.output.absolute() if args.output is not None else None,
            args.boilerplate_input.absolute()
            if args.boilerplate_input is not None
            else None,
            args.sources_dir.absolute()
            if args.sources_dir is not None
            else None,
            args.package_dir.absolute()
            if args.package_dir is not None
            else None,
            args.delivery_dir.absolute()
            if args.delivery_dir is not None
            else None,
            compile_only=args.compile_only,
        )
    except subprocess.CalledProcessError as error:
        return (
            error.returncode
            if error.returncode > 0
            else 128 - error.returncode
        )
    except (OSError, ValueError) as error:
        print(f"Verification failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
