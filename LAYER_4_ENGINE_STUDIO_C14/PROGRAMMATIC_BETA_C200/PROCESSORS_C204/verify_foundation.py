"""Check the Model-to-Structure handoff against a disposable DuckDB file."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent / "PROJECT_STRUCTURE_C214"))
sys.path.insert(0, str(Path(__file__).resolve().parent / "ARCHITECTURE_C215"))
from formal_spec_engine import compile_formal_specs
from formal_spec_fixture import LeanFixture, declare_endpoint
from structure_engine import compile_structure


def digest(data):
    return hashlib.sha256(data.encode()).hexdigest()


def document(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def identity(source, template, **fields):
    if template == "component_manifest":
        fields.setdefault("parameters", {"order": {"ordered": False}, "execution": "In-Process"})
    return {"source": source, "template": template, "status": "active", "identity": fields}


def compare_contracts(database, scratch, lean, model_basis, structure_basis):
    verifier = Path(__file__).resolve().parents[3] / "_anechoic_anechoic" / (
        "LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/"
        "programmatic-beta-endpoints/verify.sh"
    )
    report = scratch / "compiled-contracts.json"
    subprocess.run(["sh", verifier, lean, report], check=True)
    compiled = json.loads(report.read_text())

    with duckdb.connect(str(database)) as connection:
        if connection.execute("SELECT basis FROM canon.mrt_model").fetchall() != [(model_basis,)]:
            raise ValueError("Formal Spec requires the published Model")
        if connection.execute("SELECT basis FROM canon.mrt_project").fetchall() != [(structure_basis,)]:
            raise ValueError("Formal Spec requires Structure from the same build")
        source_rows = connection.execute(
            "SELECT id, identity FROM canon.mrt_endpoints WHERE basis = ?", [structure_basis],
        ).fetchall()
        endpoints = {
            (manifest["owner"], manifest["name"]): key
            for key, raw in source_rows
            for manifest in [json.loads(raw)]
        }
        compiled_keys = [(row["component_id"], row["endpoint"]) for row in compiled]
        if len(compiled_keys) != len(set(compiled_keys)) or set(compiled_keys) != endpoints.keys():
            raise ValueError("Compiled Contracts do not match the published Endpoint identities")
        parents = {
            key: json.loads(raw)["parent"]
            for key, raw in connection.execute(
                "SELECT id, identity FROM canon.mrt_components WHERE basis = ?", [structure_basis],
            ).fetchall()
        }
        if any(parents.get(row["component_id"]) != row["access_parent"] for row in compiled):
            raise ValueError("The checked parent access limits do not match the published Structure")

        return [{**row, "endpoint_id": endpoints[key]} for key, row in zip(compiled_keys, compiled, strict=True)]


def publish_formal_specs(database, scratch, lean, model_basis, structure_basis):
    policy = Path(__file__).resolve().parents[3] / "_anechoic_anechoic" / (
        "LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/policy-library"
    )
    compiler = LeanFixture(lean, scratch / "project-spec-compiler", policy)
    with duckdb.connect(str(database)) as connection:
        (actual_model_basis, model_json), = connection.execute("SELECT basis, model FROM canon.mrt_model").fetchall()
        (actual_structure_basis, project_json), = connection.execute("SELECT basis, identity FROM canon.mrt_project").fetchall()
        model, project = json.loads(model_json), json.loads(project_json)
        components = {
            identifier: json.loads(raw)
            for identifier, raw in connection.execute(
                "SELECT id, identity FROM canon.mrt_components WHERE basis = ?", [structure_basis],
            ).fetchall()
        }
        endpoints = {
            identifier: json.loads(raw)
            for identifier, raw in connection.execute(
                "SELECT id, identity FROM canon.mrt_endpoints WHERE basis = ?", [structure_basis],
            ).fetchall()
        }
        assert actual_model_basis == model_basis == digest(model_json)
        assert actual_structure_basis == structure_basis == digest(document([model_basis, project, components, endpoints]))
        declarations = [json.loads(raw) for (raw,) in connection.execute(
            "SELECT manifest FROM atom_processor.mrt_atoms ORDER BY source",
        ).fetchall()]
        specs, warnings = compile_formal_specs(
            model, project, components, endpoints, declarations, compiler.check_endpoint, compiler.check_call,
        )
        assert set(specs) == {"EP1"}
        assert {warning["endpoint_id"] for warning in warnings} == {"EP2", "EP3"}
        assert "has no matching Contract Endpoint" in next(
            warning["diagnostic"] for warning in warnings if warning["endpoint_id"] == "EP2"
        )
        assert "Unavailable Formal Spec" in next(
            warning["diagnostic"] for warning in warnings if warning["endpoint_id"] == "EP3"
        )
        connection.execute("BEGIN TRANSACTION")
        connection.execute("""
            CREATE TABLE canon.mrt_formal_spec (
                endpoint_id VARCHAR PRIMARY KEY, model_basis VARCHAR NOT NULL,
                structure_basis VARCHAR NOT NULL, spec JSON NOT NULL
            )
        """)
        if specs:
            connection.executemany("INSERT INTO canon.mrt_formal_spec VALUES (?, ?, ?, ?)", [
                (identifier, model_basis, structure_basis, document(spec))
                for identifier, spec in specs.items()
            ])
        connection.execute("COMMIT")
        published = {identifier: json.loads(raw) for identifier, raw in connection.execute(
            "SELECT endpoint_id, spec FROM canon.mrt_formal_spec WHERE model_basis = ? AND structure_basis = ?",
            [model_basis, structure_basis],
        ).fetchall()}
        assert published == specs
        return published, warnings


def verify(model_path, lean=None):
    model_text = model_path.read_text()
    model_hash = digest(model_text)
    model = json.loads(model_text)
    templates = {row["id"]: row for row in model["templates"]}
    assert templates["component_manifest"]["sections"] == ["Purpose", "Formal Identity", "Formal Contract"]
    assert templates["endpoint_manifest"]["sections"] == [
        "Purpose", "Formal Identity", "Formal Contract", "Formal Solution",
    ]

    roster = [
        identity("FX-S-100@1", "project_manifest", id="C14", name="Foundation fixture"),
        identity("FX-S-101@1", "component_manifest", id="C213", name="Project Model", parent="C204"),
        identity("FX-S-102@1", "component_manifest", id="C218", name="Atom Revision Lifecycle Tools", parent="C205"),
        identity("FX-S-113@1", "component_manifest", id="C204", name="Processors", parent="C14",
                 parameters={"order": {"ordered": True, "number": 3}, "execution": "In-Process"}),
        identity("FX-S-114@1", "component_manifest", id="C205", name="Tools", parent="C14"),
        {**identity("FX-S-103@1", "endpoint_manifest", id="EP1", name="build_model", owner="C213"),
         **declare_endpoint("build_model")},
        {**identity("FX-S-104@1", "endpoint_manifest", id="EP2", name="atom_lifecycle_create_update_atom", owner="C218"),
         **declare_endpoint("atom_lifecycle_create_update_atom", wrong_solution=True)},
        {**identity("FX-S-105@1", "endpoint_manifest", id="EP3", name="atom_lifecycle_change_atom_status", owner="C218"),
         **declare_endpoint("atom_lifecycle_change_atom_status", ("C218", "atom_lifecycle_create_update_atom"))},
        identity("FX-S-120@1", "component_manifest", id="C220", name="Missing Order Number", parent="C14",
                 parameters={"order": {"ordered": True}, "execution": "In-Process"}),
        identity("FX-S-124@1", "component_manifest", id="C224", name="Missing Ordered", parent="C14",
                 parameters={"order": {}, "execution": "In-Process"}),
        identity("FX-S-125@1", "component_manifest", id="C225", name="Unexpected Number", parent="C14",
                 parameters={"order": {"ordered": False, "number": 3}, "execution": "In-Process"}),
        identity("FX-S-121@1", "component_manifest", id="C221", name="Child", parent="C220"),
        identity("FX-S-122@1", "component_manifest", id="C222", name="Grandchild", parent="C221"),
        identity("FX-S-123@1", "endpoint_manifest", id="EP20", name="Skipped Endpoint", owner="C222"),
        {
            **identity("FX-S-106@1", "endpoint_manifest", id="EP4", name="draft_only", owner="C999"),
            "status": "draft",
        },
    ]
    with TemporaryDirectory(prefix="canon-foundation-") as directory:
        database = Path(directory) / "project.duckdb"
        with duckdb.connect(str(database)) as connection:
            # These columns belong to the disposable fixture. The table names follow the Beta catalog.
            connection.execute("""
                CREATE SCHEMA atom_processor;
                CREATE SCHEMA canon;
                CREATE TABLE atom_processor.mrt_atoms (source VARCHAR PRIMARY KEY, manifest JSON NOT NULL);
                CREATE TABLE canon.mrt_model (basis VARCHAR PRIMARY KEY, model JSON NOT NULL);
                CREATE TABLE canon.mrt_resolved_templates (
                    id VARCHAR PRIMARY KEY, basis VARCHAR NOT NULL, template JSON NOT NULL
                );
                CREATE TABLE canon.mrt_project (basis VARCHAR PRIMARY KEY, identity JSON NOT NULL);
                CREATE TABLE canon.mrt_components (id VARCHAR PRIMARY KEY, basis VARCHAR NOT NULL, identity JSON NOT NULL);
                CREATE TABLE canon.mrt_endpoints (id VARCHAR PRIMARY KEY, basis VARCHAR NOT NULL, identity JSON NOT NULL);
            """)
            connection.executemany(
                "INSERT INTO atom_processor.mrt_atoms VALUES (?, ?)",
                [(manifest["source"], document(manifest)) for manifest in roster],
            )
            connection.execute("BEGIN TRANSACTION")
            connection.execute("INSERT INTO canon.mrt_model VALUES (?, ?)", [model_hash, model_text])
            connection.executemany(
                "INSERT INTO canon.mrt_resolved_templates VALUES (?, ?, ?)",
                [(name, model_hash, document(template)) for name, template in templates.items()],
            )
            connection.execute("COMMIT")

            basis, published = connection.execute("SELECT basis, model FROM canon.mrt_model").fetchone()
            if basis != model_hash or digest(published) != basis:
                raise ValueError("Published Model does not match its content hash")
            resolved = connection.execute(
                "SELECT template FROM canon.mrt_resolved_templates WHERE basis = ? ORDER BY id", [basis],
            ).fetchall()
            resolved_model = json.loads(published)
            resolved_model["templates"] = [json.loads(row[0]) for row in resolved]
            if {row["id"]: row for row in resolved_model["templates"]} != templates:
                raise ValueError("Resolved Templates do not match the published Model")
            active = [json.loads(row[0]) for row in connection.execute(
                "SELECT manifest FROM atom_processor.mrt_atoms ORDER BY source",
            ).fetchall()]
            project, components, endpoints, warnings = compile_structure(resolved_model, active)
            assert project is not None
            assert set(components) == {"C204", "C205", "C213", "C218"}
            assert set(endpoints) == {"EP1", "EP2", "EP3"}
            assert {warning["source"] for warning in warnings} == {
                "FX-S-120@1", "FX-S-121@1", "FX-S-122@1", "FX-S-123@1", "FX-S-124@1", "FX-S-125@1",
            }
            structure_hash = digest(document([basis, project, components, endpoints]))
            connection.execute("BEGIN TRANSACTION")
            connection.execute("INSERT INTO canon.mrt_project VALUES (?, ?)", [structure_hash, document(project)])
            connection.executemany(
                "INSERT INTO canon.mrt_components VALUES (?, ?, ?)",
                [(key, structure_hash, document(row)) for key, row in components.items()],
            )
            connection.executemany(
                "INSERT INTO canon.mrt_endpoints VALUES (?, ?, ?)",
                [(key, structure_hash, document(row)) for key, row in endpoints.items()],
            )
            connection.execute("COMMIT")

            controls = (
                ("missing Project Model template", {**resolved_model, "templates": []}, active, "FX-S-100@1"),
                ("unknown component parent", resolved_model,
                 [*active, identity("FX-S-107@1", "component_manifest", id="C215", name="Orphan", parent="C999")],
                 "FX-S-107@1"),
                ("component parent cycle", resolved_model,
                 [*active, identity("FX-S-108@1", "component_manifest", id="C216", name="Cycle", parent="C216")],
                 "FX-S-108@1"),
                ("unknown Endpoint owner", resolved_model,
                 [*active, identity("FX-S-109@1", "endpoint_manifest", id="EP5", name="Wrong owner", owner="C999")],
                 "FX-S-109@1"),
                ("missing Endpoint owner", resolved_model,
                 [*active, identity("FX-S-112@1", "endpoint_manifest", id="EP7", name="Missing owner")], "FX-S-112@1"),
                ("duplicate Endpoint identity", resolved_model,
                 [*active, identity("FX-S-110@1", "endpoint_manifest", id="EP1", name="Duplicate", owner="C213")],
                 "FX-S-110@1"),
                ("Contract content passed as Identity", resolved_model,
                 [*active, identity("FX-S-111@1", "endpoint_manifest", id="EP6", name="Mixed",
                                    owner="C213", contract="not an Identity field")], "FX-S-111@1"),
            )
            warning_controls = []
            for label, candidate_model, candidate_roster, source in controls:
                candidate_project, candidate_components, candidate_endpoints, messages = compile_structure(
                    candidate_model, candidate_roster,
                )
                diagnostic, = (warning for warning in messages if warning["source"] == source)
                if label == "missing Project Model template":
                    assert (candidate_project, candidate_components, candidate_endpoints) == (None, {}, {})
                else:
                    assert (candidate_project, candidate_components, candidate_endpoints) == (
                        project, components, endpoints,
                    ), label
                warning_controls.append({"case": label, **diagnostic})

        with duckdb.connect(str(database), read_only=True) as reader:
            assert reader.execute("SELECT basis FROM canon.mrt_model").fetchall() == [(model_hash,)]
            assert reader.execute("SELECT basis FROM canon.mrt_project").fetchall() == [(structure_hash,)]
            assert reader.execute("SELECT id, basis FROM canon.mrt_endpoints ORDER BY id").fetchall() == [
                (key, structure_hash) for key in sorted(endpoints)
            ]
        contract_comparison = None
        formal_specs, formal_spec_warnings = None, None
        if lean is not None:
            contract_comparison = compare_contracts(
                database, Path(directory), lean, model_hash, structure_hash,
            )
            formal_specs, formal_spec_warnings = publish_formal_specs(
                database, Path(directory), lean, model_hash, structure_hash,
            )
    return {
        "model_basis": model_hash,
        "structure_basis": structure_hash,
        "project": project,
        "components": components,
        "endpoints": endpoints,
        "templates": len(templates),
        "warnings": warnings,
        "warning_controls": warning_controls,
        "contract_comparison": contract_comparison,
        "formal_specs": formal_specs,
        "formal_spec_warnings": formal_spec_warnings,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path, help="JSON export produced by the Lean Model verifier")
    parser.add_argument("receipt", type=Path, help="New file for the verified Model and Structure basis")
    parser.add_argument("--lean", type=Path, help="Compare the compiled Endpoint Contracts after publishing Structure")
    args = parser.parse_args()
    result = verify(args.model, args.lean.resolve() if args.lean else None)
    with args.receipt.open("x") as output:
        json.dump(result, output, indent=2)
        output.write("\n")


if __name__ == "__main__":
    main()
