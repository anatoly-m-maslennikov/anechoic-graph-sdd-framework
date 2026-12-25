"""Check that the C211/DB validators reject deliberate conformance faults.

Only private temporary copies are changed. Runtime checks use the in-memory
recording port; this tool does not run mutated SQL or open a real database.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
STUDIO = Path("ENGINE_STUDIO_C200")
LOADER = STUDIO / "SOURCE_LOADERS_C203/ANECHOIC_LOADER_C211"
ADAPTER = STUDIO / "LIBRARIES/DB_ADAPTER_C209"
FORMAL = ROOT / "_anechoic_anechoic" / STUDIO / "_SPEC/FORMAL_LEAN"
ENDPOINTS = FORMAL / "programmatic-endpoints"
PACKAGE = LOADER / "load_anechoic"

PYTHON_CONTROLS = (
    (
        "stale_active_pin",
        PACKAGE / "load_anechoic__spec_bind.yaml",
        "AN-S-5352@3",
        "AN-S-5352@2",
        "C211: incorrect Active Atom pin",
    ),
    (
        "raw_exception_escape",
        PACKAGE / "__init__.py",
        "except LoadError as error:",
        "except ValueError as error:",
        "LoadError: invalid_input",
    ),
    (
        "reply_omitted",
        PACKAGE / "__init__.py",
        "return PipelineReply(\n"
        "        result=committed, confirmed_effects=committed.confirmed_effects\n"
        "    )",
        "return committed",
        "C211 callable omitted PipelineReply",
    ),
    (
        "foreign_watcher_admitted",
        PACKAGE / "__init__.py",
        "        or request.watcher_id != watcher.watcher_id\n",
        "",
        "C211 admitted refused request: wrong_watcher",
    ),
    (
        "foreign_grant_owner",
        PACKAGE / "__init__.py",
        '                "original_component",\n',
        "",
        "C211 accepted foreign grant owner",
    ),
    (
        "bypass_bound_write_sql",
        PACKAGE / "__init__.py",
        "staged = _commit(\n            transaction,\n"
        "            lambda: adapter.write_sql(",
        "staged = _commit(\n            transaction,\n"
        "            lambda: adapter.internal_batch(",
        "C211 DB writes bypass the bound C209 write_sql endpoint",
    ),
    (
        "undeclared_staging_table",
        PACKAGE / "_staging.py",
        "INSERT INTO anechoic_loader.stg_atoms (",
        "INSERT INTO other_schema.stg_atoms (",
        "C211 stage SQL or parameters differ: initial",
    ),
    (
        "marker_uncertainty_discarded",
        PACKAGE / "_types.py",
        " or any(\n"
        "            error.is_unknown for error in self.additional_errors\n"
        "        )",
        "",
        "C211 failed to propagate unknown settlement: failed",
    ),
    (
        "internal_db_refusal_reported_as_caller_error",
        PACKAGE / "__init__.py",
        "code = (\n"
        '            "required_request_refused"\n'
        '            if err.code == "invalid_input"\n'
        "            else err.code\n"
        "        )",
        "code = err.code",
        "C211 leaked a required DB refusal as caller input error",
    ),
    (
        "model_rejection_leaks_into_c211",
        PACKAGE / "__init__.py",
        '        if change.kind == "removed":\n',
        "        if (isinstance(carrier, StagedAtom) and isinstance(carrier.header, dict)\n"
        '                and carrier.header.get("state", {}).get("version") == 0):\n'
        '            return False\n        if change.kind == "removed":\n',
        "model_revision_zero",
    ),
)

LEAN_CONTROLS = (
    (
        "loader_batch_authority_removed",
        ENDPOINTS / "DbAdapter.lean",
        '| .anechoicLoader => ["load_anechoic", "prepare_schema"].contains operation',
        '| .anechoicLoader => operation == "prepare_schema"',
    ),
    (
        "transaction_result_validation_bypassed",
        FORMAL / "policy-library/DbAdapterSolution.lean",
        "(·.matches request) (server.execute_query .rw exchange request)",
        "(fun result => result.receipt.matches request) (server.execute_query .rw exchange request)",
    ),
)


def mutate(text, old, new):
    if text.count(old) != 1 or old == new:
        raise ValueError(f"Control requires one exact displacement: {old!r}")
    return text.replace(old, new, 1)


def run(command, *, env=None, cwd=None, timeout=90):
    return subprocess.run(
        command,
        cwd=cwd,
        env=env,
        timeout=timeout,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )


def expect_pass(result):
    if result.returncode != 0:
        raise RuntimeError(
            f"Control baseline/setup failed ({result.returncode}):\n{result.stdout}"
        )


def expect_rejection(name, result, evidence):
    if not (result.returncode > 0 and evidence in result.stdout):
        raise RuntimeError(
            f"{name}: expected named rejection {evidence!r}, got {result.returncode}"
            f"\n{result.stdout}"
        )
    print(f"REJECTED {name}", flush=True)
    return {"control": name, "result": "rejected", "evidence": evidence}


def python_controls(scratch, atom, cases):
    for directory in (LOADER, ADAPTER):
        shutil.copytree(
            ROOT / directory,
            scratch / directory,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
    entry = scratch / LOADER / "tests/c211_generated.py"
    command = [sys.executable, "-B", entry, atom, cases]
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"PYTHONOPTIMIZE", "PYTHONPATH"}
    }
    expect_pass(run(command, env=env, cwd=scratch))
    rows = []
    for name, relative, old, new, message in PYTHON_CONTROLS:
        path = scratch / relative
        original = path.read_text(encoding="utf-8")
        path.write_text(mutate(original, old, new), encoding="utf-8")
        try:
            rows.append(
                expect_rejection(
                    name,
                    run(command, env=env, cwd=scratch),
                    message
                    if name == "raw_exception_escape"
                    else "AssertionError: " + message,
                )
            )
        finally:
            path.write_text(original, encoding="utf-8")
    return rows


def lean_controls(scratch, lean):
    baseline = [
        lean,
        "-DwarningAsError=true",
        ENDPOINTS / "C211DatabaseAlignmentChecks.lean",
    ]
    expect_pass(run(baseline, cwd=ENDPOINTS))
    rows = []
    for name, source, old, new in LEAN_CONTROLS:
        overlay = scratch / name
        overlay.mkdir()
        path = overlay / source.name
        path.write_text(
            mutate(source.read_text(encoding="utf-8"), old, new),
            encoding="utf-8",
        )
        dependency_path = os.environ.get("LEAN_PATH", "")
        env = {
            **os.environ,
            "LEAN_PATH": os.pathsep.join(
                filter(None, (str(overlay), dependency_path))
            ),
        }
        expect_pass(
            run(
                [
                    lean,
                    "-DwarningAsError=true",
                    "-o",
                    path.with_suffix(".olean"),
                    path.name,
                ],
                env=env,
                cwd=overlay,
            )
        )
        rows.append(
            expect_rejection(
                name,
                run(baseline, env=env, cwd=ENDPOINTS),
                "Tactic `decide` evaluated that the proposition",
            )
        )
    wiring = ENDPOINTS / "ComponentWiring.lean"
    expect_pass(run([lean, "-DwarningAsError=true", wiring], cwd=ENDPOINTS))
    without_edge = scratch / wiring.name
    without_edge.write_text(
        mutate(
            wiring.read_text(encoding="utf-8"),
            '  ⟨.sourceLoaders, .anechoicLoader, "load_anechoic"⟩,\n',
            "",
        ),
        encoding="utf-8",
    )
    rows.append(
        expect_rejection(
            "c203_c211_required_edge_removed",
            run(
                [
                    lean,
                    f"--root={scratch}",
                    "-DwarningAsError=true",
                    without_edge,
                ],
                cwd=ENDPOINTS,
            ),
            "requiredAndDeclared requiredCalls c203C211LoadEdge = true",
        )
    )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("atom", type=Path)
    parser.add_argument("cases", type=Path)
    parser.add_argument(
        "--lean",
        type=Path,
        required=True,
        help="Lean executable; LEAN_PATH must contain checked dependencies",
    )
    parser.add_argument(
        "--report", type=Path, help="optional JSON rejection report"
    )
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="c211-violations-") as tmp:
        scratch = Path(tmp)
        rows = python_controls(
            scratch,
            args.atom.resolve(strict=True),
            args.cases.resolve(strict=True),
        )
        rows.extend(lean_controls(scratch, args.lean.resolve(strict=True)))
    if args.report:
        args.report.write_text(
            json.dumps({"controls": rows}, indent=2) + "\n", encoding="utf-8"
        )
    print(
        f"PASS {len(rows)} intentional C211/DB conformance violations rejected"
    )


if __name__ == "__main__":
    main()
