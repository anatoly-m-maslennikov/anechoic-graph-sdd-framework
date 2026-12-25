"""Draft C217 checkpoint: native staging, compiled C213, and a DuckDB guard.

It deliberately does not publish MRT data or run the C217 Runtime handoff.
"""

import argparse
import json
import os
import subprocess
from pathlib import Path

import duckdb

from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.project_staging_runtime import (
    ProjectStagingBinding,
    ProjectStagingRuntime,
)
from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.ENGINE_RUNTIME_C201__tests.native_fixture import (
    native_project,
)
from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.ENGINE_RUNTIME_C201__tests.runtime_staging_process import (
    reader,
)


def carriers(atoms):
    for name, version, atom_id, component in (
        ("valid", 1, "AN-S-100", "C1"),
        ("zero", 0, "AN-S-101", "C1"),
        ("missing", 1, None, "C1"),
        ("foreign", 1, "AN-S-103", "C999"),
    ):
        header = dict(
            atom_family="SPEC",
            container=dict(component=component),
            tier=1,
            context=dict(template="decision", viewpoint="SPEC"),
            state=dict(status="ready", version=version),
        )
        if atom_id is not None:
            header["atom_id"] = atom_id
        (atoms / f"{name}.md").write_text(
            f"---\n{json.dumps(header)}\n---\n\n## Summary\n\n{name} Decision\n"
        )


def capture(binary, populate=carriers):
    with native_project(binary) as (root, scope, _, grants, adapter):
        project = root / "project"
        atoms = project / "_anechoic"
        atoms.mkdir(parents=True)
        populate(atoms)
        rw = adapter(grants.writer)
        binding = ProjectStagingBinding(
            project,
            atoms,
            scope,
            rw,
            rw.open_write("capture"),
            grants.statement,
            grants.batch,
        )
        owner = ProjectStagingRuntime(binding)
        try:
            reply = owner.start("test-decision", "decision-generation")
            assert reply.result, reply
            result = reader(adapter, grants)(
                "SELECT filepath, filename, header::VARCHAR, content::VARCHAR FROM anechoic_loader.stg_atoms ORDER BY filepath"
            )
            return [
                dict(
                    path=path,
                    filename=filename,
                    header=header,
                    content=content,
                )
                for path, filename, header, content in result
            ]
        finally:
            owner.stop()


def check_source_guard(db, rows, report):
    db.execute(
        "CREATE TEMP TABLE c217_staged_atoms (filepath VARCHAR, filename VARCHAR, header JSON, content JSON)"
    )
    db.executemany(
        "INSERT INTO c217_staged_atoms VALUES (?, ?, ?, ?)",
        [
            (row["path"], row["filename"], row["header"], row["content"])
            for row in rows
        ],
    )
    assert db.execute(report["sql"], report["parameters"]).fetchone() == (
        True,
    )
    db.execute("CREATE TABLE checkpoint (id INTEGER)")
    db.begin()
    db.execute("INSERT INTO checkpoint VALUES (1)")
    db.execute(
        "UPDATE c217_staged_atoms SET content = ? WHERE filename = ?",
        ['{"Summary":"changed"}', "valid.md"],
    )
    try:
        db.execute(report["sql"], report["parameters"])
    except duckdb.Error as error:
        assert "Retained Atom candidate contents changed" in str(error), error
    else:
        raise AssertionError("Changed carrier content was admitted")
    finally:
        db.rollback()
    assert db.execute("SELECT count(*) FROM checkpoint").fetchone() == (0,)
    print(
        f"PASS unchanged and changed staged bytes; DuckDB {duckdb.__version__} rolled back"
    )


def prepare_basis(db):
    db.execute("CREATE SCHEMA canon")
    db.execute("CREATE TABLE canon.mrt_model (basis VARCHAR, payload JSON)")
    db.execute(
        "CREATE TABLE canon.mrt_resolved_templates (basis VARCHAR, payload JSON)"
    )
    db.execute(
        "INSERT INTO canon.mrt_model VALUES (?, ?)", ["same", '{"z": 2,"a":1}']
    )
    db.execute(
        "INSERT INTO canon.mrt_resolved_templates VALUES (?, ?), (?, ?)",
        ["same", '{"id":"decision"}', "same", '{"id":"model_declaration"}'],
    )
    return [
        db.execute(
            f"SELECT to_json(list(to_json(t) ORDER BY to_json(t)::VARCHAR))::VARCHAR FROM {table} t"
        ).fetchone()[0]
        for table in ("canon.mrt_model", "canon.mrt_resolved_templates")
    ]


def check_basis_guard(db, report):
    assert db.execute(report["sql"], report["parameters"]).fetchone() == (
        True,
    )
    for table in ("canon.mrt_model", "canon.mrt_resolved_templates"):
        db.begin()
        db.execute(f"UPDATE {table} SET payload = ?", ['{"changed":true}'])
        try:
            db.execute(report["sql"], report["parameters"])
        except duckdb.Error as error:
            assert "Installed Model or Templates changed" in str(error), error
        else:
            raise AssertionError(
                f"Changed row data under the same basis was admitted: {table}"
            )
        finally:
            db.rollback()
    print(
        "PASS Model and Template payload changes under an unchanged basis were refused"
    )


def check(binary, lean, root):
    rows = capture(binary)
    inputs = root / "actual-staged-rows.json"
    inputs.write_text(json.dumps(rows))
    output = root / "c213-and-guard.json"
    driver = (
        Path(__file__)
        .with_name("DecisionValidationCheckpoint.lean")
        .resolve(strict=True)
    )
    db = duckdb.connect()
    basis = root / "basis-row-images.json"
    basis.write_text(json.dumps(prepare_basis(db)))
    subprocess.run(
        [
            lean,
            "-DwarningAsError=true",
            "--run",
            driver,
            inputs,
            basis,
            output,
        ],
        cwd=root,
        check=True,
        env=os.environ,
    )
    report = json.loads(output.read_text())
    verdicts = {
        Path(row["path"]).stem: row["issue"] for row in report["verdicts"]
    }
    print(json.dumps(verdicts, indent=2))
    assert verdicts["valid"] is None, verdicts
    assert verdicts["zero"].startswith("Header.Revision.version:"), verdicts
    assert verdicts["missing"].startswith("Header.Identity.ID:"), verdicts
    assert "IS_CONTAINED_BY" in verdicts["foreign"], verdicts
    check_source_guard(db, rows, report["source_guard"])
    check_basis_guard(db, report["basis_guard"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("lean", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    if (Path(__file__).resolve().parents[4] / ".git").exists():
        parser.error("Run only in an isolated Git archive")
    report = args.report.resolve()
    report.mkdir()
    check(
        args.binary.resolve(strict=True),
        args.lean.resolve(strict=True),
        report,
    )


if __name__ == "__main__":
    main()
