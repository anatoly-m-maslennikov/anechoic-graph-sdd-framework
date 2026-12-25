"""Run fault controls for the Canonical Manifest verifier with the pinned Lean."""

# Pyright cannot inspect this script's local, non-package `verify` module.
# pyright: reportAttributeAccessIssue=false

import argparse
import json
import os
import subprocess
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from verify import (
    LAYERS,
    ManifestCompilerFailure,
    _check_import_graph,
    _compile_manifest_batch,
    _compile_manifests,
    _manifest_dependencies,
    _prepare_manifest_driver,
    _require_complete_manifest_roster,
    prepare_sources,
)


def require_failure(expected_phase, compile_manifest):
    try:
        compile_manifest()
    except ManifestCompilerFailure as error:
        assert error.phase == expected_phase, error
    else:
        raise AssertionError(
            f"Expected compiler failure during {expected_phase}"
        )


def check_driver(command, scratch):
    sources = scratch / "sources"
    sources.mkdir(parents=True)
    env = dict(os.environ, LEAN_PATH=str(scratch))
    runner = _prepare_manifest_driver(command, scratch, sources, env)

    def compile_isolated(name):
        path = Path(f"{name}.lean")
        destination = scratch / "isolated" / path.with_suffix(".olean")
        receipt = destination.with_suffix(".outcome.json")
        destination.parent.mkdir(parents=True, exist_ok=True)
        result = subprocess.run(
            [
                *command,
                "--run",
                sources / "run_canonical_manifest.lean",
                name,
                sources / path,
                destination,
                receipt,
            ],
            cwd=sources,
            env=env,
            check=True,
        )
        assert result.returncode == 0
        try:
            return json.loads(receipt.read_text())["status"]
        except (OSError, ValueError, KeyError) as error:
            raise AssertionError("isolated compiler omitted its outcome") from error

    def debug_entries():
        try:
            return json.loads(
                (scratch / "manifest-batch.result.json").read_text()
            )["debug"]
        except (OSError, ValueError, KeyError) as error:
            raise AssertionError("batch compiler omitted debug evidence") from error

    def child_receipt(debug):
        try:
            path = Path(debug[0]["diagnostic_receipt"])
            receipt = json.loads(path.read_text())
        except (OSError, ValueError, KeyError) as error:
            raise AssertionError("batch compiler omitted its child receipt") from error
        assert path.is_relative_to(scratch)
        return receipt

    def compile_manifest(name, source):
        path = Path(f"{name}.lean")
        if source is not None:
            (sources / path).write_text(source)
        entry = {
            "dependencies": _manifest_dependencies(name, path, []),
            "file": path.as_posix(),
            "ready": True,
        }
        accepted, skipped, stopped = _compile_manifest_batch(
            command, runner, scratch, sources, env, [], [entry]
        )
        if stopped is not None:
            raise ManifestCompilerFailure(
                Path(stopped["source"]),
                stopped["phase"],
                stopped["diagnostic"],
            )
        assert (accepted == [name]) != (name in skipped)
        return skipped.get(name)

    assert compile_manifest("Good", "def good : Nat := 1\n") is None
    assert "Type mismatch" in compile_manifest(
        "BadType", 'def bad : Nat := "invalid"\n'
    )
    assert compile_isolated("Good") == "compiled"
    assert compile_isolated("BadType") == "declaration_rejected"
    bad_type_debug = debug_entries()
    assert len(bad_type_debug) == 1
    assert bad_type_debug[0] | {"original_diagnostic": None, "diagnostic_receipt": None} == {
        "source": "BadType.lean",
        "module": "BadType",
        "phase": "manifest_rejected",
        "original_diagnostic": None,
        "diagnostic_receipt": None,
        "dependencies": _manifest_dependencies("BadType", Path("BadType.lean"), []),
    }
    assert "Type mismatch" in bad_type_debug[0]["original_diagnostic"]
    marker = sources / "elaboration-marker"
    assert "Type mismatch" in compile_manifest(
        "ElaborationMarker",
        "import Lean\n"
        "run_cmd do\n"
        f'  let path : System.FilePath := "{marker.as_posix()}"\n'
        "  let prior ← if ← path.pathExists then IO.FS.readFile path else pure \"\"\n"
        "  IO.FS.writeFile path (prior ++ \"x\")\n"
        'def marker_bad : Nat := "invalid"\n',
    )
    assert marker.read_text() == "x"
    marker_debug = debug_entries()
    assert marker_debug[0]["phase"] == "manifest_rejected"
    assert child_receipt(marker_debug)["status"] == "declaration_rejected"
    assert "unexpected end of input" in compile_manifest(
        "BadHeader", "import\n"
    )
    assert "unused" in compile_manifest(
        "BadLint", "def bad (unused : Nat) := 1\n"
    )
    require_failure("read_source", lambda: compile_manifest("Missing", None))
    missing_debug = debug_entries()
    assert missing_debug[0]["phase"] == "read_source"
    missing_receipt = child_receipt(missing_debug)
    assert missing_receipt["status"] == "compiler_failure"
    assert missing_receipt["phase"] == "read_source"
    assert missing_receipt["diagnostic"]
    require_failure(
        "load_imports",
        lambda: compile_manifest("MissingDependency", "import Good.Missing\n"),
    )
    import_debug = debug_entries()
    assert import_debug[0]["phase"] == "load_imports"
    assert child_receipt(import_debug)["phase"] == "load_imports"
    (scratch / "Unwritable.olean").mkdir()
    require_failure(
        "write_module",
        lambda: compile_manifest("Unwritable", "def unwritable := 1\n"),
    )
    child = sources / "run_canonical_manifest.lean"
    child.write_text("def main : IO UInt32 := pure 1\n")
    require_failure("run_compiler", lambda: compile_manifest("Exit", None))
    child.write_text("def main : IO Unit := pure ()\n")
    require_failure("read_outcome", lambda: compile_manifest("NoOutcome", None))
    assert not list((scratch / "fast-failure-diagnostics").rglob("*.olean"))
    foundation = _manifest_dependencies("MissingFoundation", Path("Foundation.lean"), [])
    accepted, skipped, stopped = _compile_manifest_batch(
        command, runner, scratch, sources, env, [foundation], []
    )
    assert not accepted and not skipped and stopped["phase"] == "load_effective_model"
    foundation_debug = debug_entries()
    assert foundation_debug == [
        {
            "source": "Canonical foundation",
            "phase": "load_effective_model",
            "original_diagnostic": foundation_debug[0]["original_diagnostic"],
            "diagnostic": foundation_debug[0]["diagnostic"],
        }
    ]
    print(
        "PASS single child elaboration, typed rejection, and failure receipt visibility"
    )


def check_schedule(command, scratch, missing_source):
    sources = scratch / "sources"
    sources.mkdir(parents=True)
    env = dict(os.environ, LEAN_PATH=str(scratch))
    layer = LAYERS[2]
    broken = f"{layer}.Broken"
    independent = f"{layer}.Independent"
    dependent = f"{layer}.Dependent"
    first, second = f"{layer}.CycleA", f"{layer}.CycleB"
    conflict = f"{layer}.LateConflict"
    after = f"{layer}.Next"
    consumer = f"{layer}.UsesConflict"
    paths = {
        broken: Path(layer) / "Broken.lean",
        independent: Path(layer) / "Independent.lean",
    }
    records = {name: (path, 3, []) for name, path in paths.items()}
    (sources / layer).mkdir()
    (sources / paths[broken]).write_text('def broken : Nat := "invalid"\n')
    if missing_source:
        paths[f"{layer}.EarlyFailure"] = Path(layer) / "EarlyFailure.lean"
        records[f"{layer}.EarlyFailure"] = (
            paths[f"{layer}.EarlyFailure"],
            3,
            [],
        )
    else:
        paths[dependent] = Path(layer) / "Dependent.lean"
        records[dependent] = (paths[dependent], 3, [broken])
        records[first] = (Path(layer) / "CycleA.lean", 3, [second])
        records[second] = (Path(layer) / "CycleB.lean", 3, [first])
        paths.update({name: records[name][0] for name in (first, second)})
        for name, code, imports in [
            (conflict, "def independent := false\n", []),
            (
                after,
                f"import {independent}\ndef next := independent\n",
                [independent],
            ),
            (
                consumer,
                f"import {conflict}\ndef uses_conflict := independent\n",
                [conflict],
            ),
        ]:
            paths[name] = Path(*name.split(".")).with_suffix(".lean")
            records[name] = paths[name], 3, imports
            (sources / paths[name]).write_text(code)
    (sources / paths[independent]).write_text("def independent := true\n")
    graph, rejected = _check_import_graph(records)
    warnings = StringIO()
    with redirect_stderr(warnings):
        if missing_source:
            require_failure(
                "read_source",
                lambda: _compile_manifests(
                    command,
                    scratch,
                    sources,
                    env,
                    graph,
                    paths,
                    records,
                    rejected,
                ),
            )
            assert not (
                scratch / paths[independent].with_suffix(".olean")
            ).exists()
        else:
            retained = _compile_manifests(
                command, scratch, sources, env, graph, paths, records, rejected
            )
            assert retained == {independent, after}
            assert (
                "environment already contains 'independent'"
                in rejected[conflict]
            )
            assert not (
                scratch / paths[conflict].with_suffix(".olean")
            ).exists()
            assert "imports skipped Declarations" in rejected[consumer]
            assert "imports skipped Declarations" in rejected[dependent]
            assert (
                "import cycle" in rejected[first]
                and "import cycle" in rejected[second]
            )
            try:
                debug = json.loads(
                    (scratch / "manifest-batch.result.json").read_text()
                )["debug"]
            except (OSError, ValueError, KeyError) as error:
                raise AssertionError("batch compiler omitted admission debug evidence") from error
            collision = next(item for item in debug if item["module"] == conflict)
            assert collision["phase"] == "manifest_rejected"
            assert "environment already contains 'independent'" in collision["original_diagnostic"]
    assert "Type mismatch" in warnings.getvalue()


def check_generated_imports(seed):
    random = Random(seed)
    for case in range(64):
        suffix = random.getrandbits(48)
        base, peer, leaf = (f"{layer}.Case{suffix}" for layer in LAYERS)
        records = {
            base: (Path(base), 1, ["Lean"]),
            peer: (Path(peer), 2, [base]),
            leaf: (Path(leaf), 3, [peer]),
        }
        graph, rejected = _check_import_graph(records)
        assert (
            graph[leaf] == [peer] and graph[peer] == [base] and not rejected
        ), (seed, case)
        for imports, diagnostic in (
            ([base], "cannot import L1"),
            ([peer, peer], "duplicate Manifest import"),
            ([f"Missing{suffix}"], "unknown Manifest import"),
        ):
            graph, rejected = _check_import_graph(
                {**records, leaf: (Path(leaf), 3, imports)}
            )
            assert graph[leaf] == [] and diagnostic in rejected[leaf], (
                seed,
                case,
                imports,
                rejected,
            )
    print(f"PASS 256 generated C213 Manifest import cases (seed {seed})")


def check_discovery(scratch):
    blueprint = scratch / "_SPEC" / "FORMAL_LEAN"
    blueprint.mkdir(parents=True)
    for layer in LAYERS:
        (scratch / layer).mkdir()
    ontology = scratch / LAYERS[2] / "_ONT" / "CONT"
    ontology.mkdir(parents=True)

    def carrier(name, status, template="node_declaration"):
        path = ontology / f"{name}.md"
        path.write_text(
            f"---\nContext:\n  Template: {template}\nState:\n  Status: {status}\n---\n"
            f"\n## Summary\n\n{name}\n\n## Formal Declaration\n\n```lean\n"
            f"def {name} := true\n```\n"
        )
        return path

    active = carrier("new_node", "active")
    carrier("old_node", "archived")
    carrier("future_node", "ready")
    carrier("new_relation", "active", "relation_declaration")
    (blueprint / "declaration-evidence.json").write_text(
        json.dumps(
            {
                "missing.md": {
                    "template": "node_declaration",
                    "carrier": "missing.md",
                },
            }
        )
    )
    (blueprint / "inventory.json").write_text("[]")
    sources = scratch / "sources"
    sources.mkdir()
    catalogs, manifests, graph, rejected = prepare_sources(blueprint, sources)
    assert (
        set(manifests) == set(graph) and len(manifests) == 2 and not rejected
    )
    assert active in {entry[0] for entry in manifests.values()}
    assert set(catalogs[Path(".")]) == {"new-node.md"}
    assert set(catalogs[Path("relations")]) == {"new_relation.md"}
    print(
        "PASS discovery includes unindexed Active Node and Relation Manifests and excludes inactive carriers"
    )


def check_complete_export_roster():
    expected = {"Foundation", "Required"}
    _require_complete_manifest_roster(expected, expected, {})
    for admitted, rejected, diagnostic in (
        ({"Foundation"}, {}, "missing: Required"),
        (expected, {"Required": "rejected"}, "rejected: Required"),
        (expected | {"Foreign"}, {}, "unexpected: Foreign"),
    ):
        try:
            _require_complete_manifest_roster(expected, admitted, rejected)
        except ValueError as error:
            assert diagnostic in str(error), error
        else:
            raise AssertionError(f"Expected incomplete roster to fail: {diagnostic}")
    print("PASS Canonical Model publication requires the complete Active roster")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lean", type=Path)
    parser.add_argument("--seed", type=int, default=213)
    args = parser.parse_args()
    command = [
        args.lean.absolute(),
        "-DwarningAsError=true",
        "-Dlinter.unusedVariables=true",
    ]
    check_generated_imports(args.seed)
    check_complete_export_roster()
    with TemporaryDirectory() as directory:
        scratch = Path(directory)
        check_discovery((scratch / "discovery").resolve())
        check_driver(command, scratch / "driver")
        check_schedule(command, scratch / "rejected", missing_source=False)
        check_schedule(command, scratch / "unavailable", missing_source=True)
    print(
        "PASS Canonical compilation retains independent Manifests after rejection and stops on compiler failure"
    )


if __name__ == "__main__":
    main()
