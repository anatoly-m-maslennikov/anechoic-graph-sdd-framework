"""Check the Model-to-Structure handoff against a disposable DuckDB file."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
from ARCHITECTURE_C215.formal_spec_engine__shared import compile_formal_specs
from ARCHITECTURE_C215.local_lean_compiler import LocalLeanCompiler
from formal_spec_fixture import declare_endpoint
from PROJECT_STRUCTURE_C214.structure_engine__shared import compile_structure
from source_binding_fixture import source_bindings

STUDIO_SPEC = (
    Path(__file__).resolve().parents[2]
    / "_anechoic_anechoic"
    / ("ENGINE_STUDIO_C200/_SPEC/FORMAL_LEAN")
)
sys.path.insert(0, str(STUDIO_SPEC / "programmatic-endpoints"))
definitions = import_module("stage_one_ddl").definitions
check_projection = import_module("projection_regression").check_projection


def digest(data):
    return hashlib.sha256(data.encode()).hexdigest()


def document(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    )


def identity(source, template, **fields):
    if template in {"component_manifest", "component_declaration"}:
        fields.setdefault(
            "parameters",
            {"order": {"ordered": False}, "execution": "In-Process"},
        )
    return {
        "source": source,
        "template": template,
        "status": "active",
        "identity": fields,
    }


def compare_contracts(
    database, scratch, lean, model_basis, structure_basis, package=None
):
    verifier = STUDIO_SPEC / "programmatic-endpoints/verify.sh"
    report = scratch / "compiled-contracts.json"
    projection = scratch / "projection-sql.json"
    command = ["sh", verifier, lean, report]
    if package is not None:
        command.append(package)
    env = {**os.environ, "STAGE_ONE_SQL_PROJECTION_RECEIPT": str(projection)}
    subprocess.run(command, check=True, env=env)
    compiled = json.loads(report.read_text())
    projection_controls = check_projection(
        json.loads(projection.read_text()), STUDIO_SPEC.parents[1]
    )

    with duckdb.connect(str(database)) as connection:
        if connection.execute(
            "SELECT basis FROM canon.mrt_model"
        ).fetchall() != [(model_basis,)]:
            raise ValueError("Formal Spec requires the published Model")
        if connection.execute(
            "SELECT basis FROM canon.mrt_project"
        ).fetchall() != [(structure_basis,)]:
            raise ValueError(
                "Formal Spec requires Structure from the same build"
            )
        source_rows = connection.execute(
            "SELECT id, identity FROM canon.mrt_endpoints WHERE basis = ?",
            [structure_basis],
        ).fetchall()
        endpoints = {
            (manifest["owner"], manifest["name"]): key
            for key, raw in source_rows
            for manifest in [json.loads(raw)]
        }
        compiled_keys = [
            (row["component_id"], row["endpoint"]) for row in compiled
        ]
        if (
            len(compiled_keys) != len(set(compiled_keys))
            or set(compiled_keys) != endpoints.keys()
        ):
            raise ValueError(
                "Compiled Contracts do not match the published Endpoint identities"
            )
        parents = {
            key: json.loads(raw)["parent"]
            for key, raw in connection.execute(
                "SELECT id, identity FROM canon.mrt_components WHERE basis = ?",
                [structure_basis],
            ).fetchall()
        }
        if any(
            parents.get(row["component_id"]) != row["access_parent"]
            for row in compiled
        ):
            raise ValueError(
                "The checked parent access limits do not match the published Structure"
            )

        compared = [
            {**row, "endpoint_id": endpoints[key]}
            for key, row in zip(compiled_keys, compiled, strict=True)
        ]
        return compared, projection_controls


def formal_spec_controls(
    model, project, components, endpoints, declarations, compiler
):
    provider, caller = endpoints["EP2"], endpoints["EP3"]
    good_provider = declare_endpoint(
        provider["name"], callers=[components[caller["owner"]]["name"]]
    )
    foreign_provider = declare_endpoint(
        provider["name"], callers=["Outside the Project"]
    )
    wrong_call = declare_endpoint(
        caller["name"],
        (provider["owner"], provider["name"]),
        call_request="Nat",
    )

    def with_specs(provider_spec, caller_spec=None):
        overrides = {provider["source"]: provider_spec}
        if caller_spec is not None:
            overrides[caller["source"]] = caller_spec
        return [
            {**row, **overrides.get(row["source"], {})} for row in declarations
        ]

    valid = with_specs(good_provider)
    cases = [
        ("matching peer call", valid, {"EP1", "EP2", "EP3"}, {}),
        (
            "caller refused",
            with_specs(foreign_provider),
            {"EP1", "EP2"},
            {"EP3": "call_admitted"},
        ),
        (
            "wrong request type",
            with_specs(good_provider, wrong_call),
            {"EP1", "EP2"},
            {"EP3": "call.request"},
        ),
        (
            "wrong Solution type",
            with_specs(
                declare_endpoint(provider["name"], wrong_solution_type=True)
            ),
            {"EP1"},
            {"EP2": "Solution has type Nat", "EP3": "Unavailable Formal Spec"},
        ),
        (
            "duplicate active source",
            [
                *valid,
                next(
                    row for row in valid if row["source"] == provider["source"]
                ),
            ],
            {"EP1"},
            {
                "EP2": "does not match its published Endpoint",
                "EP3": "Unavailable Formal Spec",
            },
        ),
        (
            "foreign Identity at published source",
            [
                {**row, "identity": {**row["identity"], "owner": "C999"}}
                if row["source"] == provider["source"]
                else row
                for row in valid
            ],
            {"EP1"},
            {
                "EP2": "does not match its published Endpoint",
                "EP3": "Unavailable Formal Spec",
            },
        ),
    ]
    receipts = []
    for label, inputs, expected, failures in cases:
        selected, warnings = compile_formal_specs(
            model,
            project,
            components,
            endpoints,
            inputs,
            compiler.check_endpoint,
            compiler.check_call,
        )
        observed = {
            warning["endpoint_id"]: warning["diagnostic"]
            for warning in warnings
        }
        assert (
            set(selected) == expected and observed.keys() == failures.keys()
        ), (label, selected, warnings)
        assert all(
            message in observed[identifier]
            for identifier, message in failures.items()
        ), (label, observed)
        receipts.append(
            {"case": label, "admitted": sorted(selected), "warnings": warnings}
        )
    return receipts, check_rebuild_trace(model, valid, provider, compiler)


def check_rebuild_trace(model, declarations, provider, compiler):
    """Exercise the same builder chain after successive edits to admitted source."""
    states = [
        (True, False, {"EP1", "EP2", "EP3"}),
        (False, False, {"EP1"}),
        (True, True, {"EP1"}),
        (True, False, {"EP1", "EP2", "EP3"}),
    ]
    receipts = []
    for active, wrong_type, expected in states:
        changed = {
            "status": "active" if active else "archived",
            **(
                declare_endpoint(provider["name"], wrong_solution_type=True)
                if wrong_type
                else {}
            ),
        }
        staged = [
            {**row, **changed} if row["source"] == provider["source"] else row
            for row in declarations
        ]
        project, components, endpoints, structure_warnings = compile_structure(
            model, staged
        )
        assert set(endpoints) == (
            {"EP1", "EP2", "EP3"} if active else {"EP1", "EP3"}
        ), endpoints
        checked, spec_warnings = compile_formal_specs(
            model,
            project,
            components,
            endpoints,
            staged,
            compiler.check_endpoint,
            compiler.check_call,
        )
        assert set(checked) == expected, (
            active,
            wrong_type,
            checked,
            spec_warnings,
        )
        assert {warning["endpoint_id"] for warning in spec_warnings} == set(
            endpoints
        ) - expected
        receipts.append(
            {
                "provider_active": active,
                "wrong_solution_type": wrong_type,
                "structure": sorted(endpoints),
                "formal_specs": sorted(checked),
                "structure_warnings": structure_warnings,
                "formal_spec_warnings": spec_warnings,
            }
        )
    return receipts


def check_direct_component_endpoints(model, scratch, compiler):
    """Publish and read back two Endpoints from a single Component carrier."""
    project_row = identity(
        "project.md",
        "project_declaration",
        id="C300",
        name="Direct Endpoint fixture",
    )
    component = identity(
        "component.md",
        "component_declaration",
        id="C301",
        name="Provider",
        parent="C300",
    )
    component["direct_endpoints"] = [
        {"id": "EP31", "name": "read"},
        {"id": "EP32", "name": "status"},
    ]
    component["formal_access"] = """def access : Api.Access where
  calls := [⟨"C301", "read"⟩]
"""
    component["formal_contract"] = """def read : endpoint_contract access where
  input := .call "read" Unit
  output := Reply (CallError Failure) Warning
  typed_errors := Reply.typed_errors (.invalid_input "Invalid request")
  side_effects := .none
  caller := .any_component
def status : endpoint_contract access where
  input := .call "status" Bool
  output := Reply (CallError Failure) Warning
  typed_errors := Reply.typed_errors (.invalid_input "Invalid request")
  side_effects := .none
  caller := .any_component
  calls := [⟨⟨"C301", "read"⟩, Unit, Reply (CallError Failure) Warning, none⟩]
"""
    component["formal_solution"] = """namespace Solution
@[endpoint] def read (_ : Unit) : Contract.read.output := { result := .success }
@[endpoint] def status (_ : Bool) : LocalSolution.Body Contract.status.output :=
  .call (.invoke ⟨"C301", "read"⟩ (.report : LocalSolution.ReplyShape (Reply (CallError Failure) Warning)) ())
    fun reply => .call (.respond .report reply) fun _ => .finish []
theorem status.conforms_contract (request : Bool) :
    LocalSolution.conforms Contract.status (status request) := by
  simp [status, LocalSolution.conforms, LocalSolution.follows_replies, Contract.status]
end Solution
"""
    rows = [project_row, component]
    project, components, endpoints, warnings = compile_structure(model, rows)
    assert not warnings and set(endpoints) == {"EP31", "EP32"}, (
        endpoints,
        warnings,
    )
    assert {(row["owner"], row["source"]) for row in endpoints.values()} == {
        ("C301", "component.md")
    }

    project_row["identity"]["parameters"] = {"require_endpoint_flow": True}
    _, _, untagged, warnings = compile_structure(model, rows)
    assert not untagged and len(warnings) == 2, (untagged, warnings)
    assert all(
        "Endpoint flow required by Project settings" in row["diagnostic"]
        for row in warnings
    )
    component["direct_endpoints"][0]["flow"] = "service"
    component["direct_endpoints"][1]["flow"] = "end_user_request"
    project, components, endpoints, warnings = compile_structure(model, rows)
    assert not warnings and {
        key: row["flow"] for key, row in endpoints.items()
    } == {
        "EP31": "service",
        "EP32": "end_user_request",
    }, (endpoints, warnings)

    model_basis = digest(document(model))
    structure_basis = digest(
        document([model_basis, project, components, endpoints])
    )
    identity_basis = digest(document(rows))
    required_tables = {
        "mrt_model",
        "mrt_project",
        "mrt_components",
        "mrt_endpoints",
        "mrt_formal_spec",
    }
    catalog = {
        name: ddl
        for owner, name, is_view, ddl in definitions(STUDIO_SPEC.parents[1])
        if owner == "canon" and name in required_tables and not is_view
    }
    assert catalog.keys() == required_tables
    with duckdb.connect(
        str(scratch / "direct-component.duckdb")
    ) as connection:
        connection.execute("CREATE SCHEMA canon")
        for ddl in catalog.values():
            connection.execute(ddl)
        connection.execute(
            "INSERT INTO canon.mrt_model VALUES (?, ?)",
            [model_basis, document(model)],
        )
        connection.execute("BEGIN TRANSACTION")
        connection.execute(
            "INSERT INTO canon.mrt_project (basis, model_basis, identity_basis, identity) VALUES (?, ?, ?, ?)",
            [structure_basis, model_basis, identity_basis, document(project)],
        )
        connection.executemany(
            "INSERT INTO canon.mrt_components VALUES (?, ?, ?)",
            [
                (identifier, structure_basis, document(row))
                for identifier, row in components.items()
            ],
        )
        connection.executemany(
            "INSERT INTO canon.mrt_endpoints (id, basis, identity) VALUES (?, ?, ?)",
            [
                (identifier, structure_basis, document(row))
                for identifier, row in endpoints.items()
            ],
        )
        connection.execute("COMMIT")
        ((published_model_basis, model_json),) = connection.execute(
            "SELECT basis, model FROM canon.mrt_model"
        ).fetchall()
        ((published_structure_basis, project_model_basis, project_json),) = (
            connection.execute(
                "SELECT basis, model_basis, identity FROM canon.mrt_project",
            ).fetchall()
        )
        published_components = {
            identifier: json.loads(raw)
            for identifier, raw in connection.execute(
                "SELECT id, identity FROM canon.mrt_components WHERE basis = ?",
                [published_structure_basis],
            ).fetchall()
        }
        published = {
            identifier: json.loads(raw)
            for identifier, raw in connection.execute(
                "SELECT id, identity FROM canon.mrt_endpoints WHERE basis = ?",
                [published_structure_basis],
            ).fetchall()
        }
        assert (
            published_model_basis
            == project_model_basis
            == model_basis
            == digest(model_json)
        )
        assert (
            published_structure_basis
            == structure_basis
            == digest(
                document(
                    [
                        model_basis,
                        json.loads(project_json),
                        published_components,
                        published,
                    ],
                )
            )
        )
        assert published_components == components and published == endpoints
        specs, warnings = compile_formal_specs(
            json.loads(model_json),
            json.loads(project_json),
            published_components,
            published,
            rows,
            compiler.check_endpoint,
            compiler.check_call,
            query=lambda sql, parameters: connection.execute(
                sql, parameters
            ).fetchall(),
        )
        assert not warnings and set(specs) == {"EP31", "EP32"}, (
            specs,
            warnings,
        )
        assert specs["EP31"]["calls"] == [] and specs["EP32"]["calls"] == [
            ["C301", "read"]
        ], specs
        assert all(
            spec["formal_access"] == component["formal_access"]
            for spec in specs.values()
        )
        connection.execute("BEGIN TRANSACTION")
        connection.executemany(
            "INSERT INTO canon.mrt_formal_spec VALUES (?, ?, ?, ?)",
            [
                (identifier, model_basis, structure_basis, document(spec))
                for identifier, spec in specs.items()
            ],
        )
        connection.execute("COMMIT")
    with duckdb.connect(
        str(scratch / "direct-component.duckdb"), read_only=True
    ) as connection:
        readback = {
            identifier: json.loads(raw)
            for identifier, raw in connection.execute(
                "SELECT endpoint_id, spec FROM canon.mrt_formal_spec WHERE model_basis = ? AND structure_basis = ?",
                [model_basis, structure_basis],
            ).fetchall()
        }
        assert readback == specs

    changed = {
        **component,
        "formal_solution": component["formal_solution"].replace(
            "def read (_ : Unit)", "def read (_ : Nat)"
        ),
    }
    checked, rejected = compile_formal_specs(
        model,
        project,
        components,
        published,
        [project_row, changed],
        compiler.check_endpoint,
        compiler.check_call,
    )
    diagnostics = {row["endpoint_id"]: row["diagnostic"] for row in rejected}
    assert not checked and diagnostics.keys() == {"EP31", "EP32"}, (
        checked,
        rejected,
    )
    assert (
        "Solution has type" in diagnostics["EP31"]
        and "Unavailable Formal Spec" in diagnostics["EP32"]
    ), rejected
    return {
        "model_basis": model_basis,
        "structure_basis": structure_basis,
        "endpoints": published,
        "formal_specs": readback,
        "wrong_direct_solution": rejected,
    }


def publish_formal_specs(
    database, scratch, lean, model_basis, structure_basis
):
    policy = STUDIO_SPEC / "policy-library"
    compiler = LocalLeanCompiler(
        lean, scratch / "project-spec-compiler", policy
    )
    with duckdb.connect(str(database)) as connection:
        ((actual_model_basis, model_json),) = connection.execute(
            "SELECT basis, model FROM canon.mrt_model"
        ).fetchall()
        ((actual_structure_basis, project_model_basis, project_json),) = (
            connection.execute(
                "SELECT basis, model_basis, identity FROM canon.mrt_project",
            ).fetchall()
        )
        assert project_model_basis == model_basis
        model, project = json.loads(model_json), json.loads(project_json)
        components = {
            identifier: json.loads(raw)
            for identifier, raw in connection.execute(
                "SELECT id, identity FROM canon.mrt_components WHERE basis = ?",
                [structure_basis],
            ).fetchall()
        }
        endpoints = {
            identifier: json.loads(raw)
            for identifier, raw in connection.execute(
                "SELECT id, identity FROM canon.mrt_endpoints WHERE basis = ?",
                [structure_basis],
            ).fetchall()
        }
        assert actual_model_basis == model_basis == digest(model_json)
        assert (
            actual_structure_basis
            == structure_basis
            == digest(document([model_basis, project, components, endpoints]))
        )
        declarations = [
            json.loads(raw)
            for (raw,) in connection.execute(
                "SELECT manifest FROM atom_processor.mrt_atoms ORDER BY source",
            ).fetchall()
        ]
        specs, warnings = compile_formal_specs(
            model,
            project,
            components,
            endpoints,
            declarations,
            compiler.check_endpoint,
            compiler.check_call,
            query=lambda sql, parameters: connection.execute(
                sql, parameters
            ).fetchall(),
        )
        assert set(specs) == {"EP1"}
        assert {warning["endpoint_id"] for warning in warnings} == {
            "EP2",
            "EP3",
        }
        assert "has no matching Contract Endpoint" in next(
            warning["diagnostic"]
            for warning in warnings
            if warning["endpoint_id"] == "EP2"
        )
        assert "Unavailable Formal Spec" in next(
            warning["diagnostic"]
            for warning in warnings
            if warning["endpoint_id"] == "EP3"
        )
        connection.execute("BEGIN TRANSACTION")
        if specs:
            connection.executemany(
                "INSERT INTO canon.mrt_formal_spec VALUES (?, ?, ?, ?)",
                [
                    (identifier, model_basis, structure_basis, document(spec))
                    for identifier, spec in specs.items()
                ],
            )
        connection.execute("COMMIT")
        published = {
            identifier: json.loads(raw)
            for identifier, raw in connection.execute(
                "SELECT endpoint_id, spec FROM canon.mrt_formal_spec WHERE model_basis = ? AND structure_basis = ?",
                [model_basis, structure_basis],
            ).fetchall()
        }
        assert published == specs
        controls, trace = formal_spec_controls(
            model, project, components, endpoints, declarations, compiler
        )
        direct = check_direct_component_endpoints(model, scratch, compiler)
        return published, warnings, controls, trace, direct


def verify(model_path, lean=None, package=None):
    model_text = model_path.read_text()
    model_hash = digest(model_text)
    model = json.loads(model_text)
    templates = {row["id"]: row for row in model["templates"]}
    assert templates["component_declaration"]["sections"] == [
        "Purpose",
        "Formal Identity",
        "Formal Access",
        "Formal Contract",
    ]
    assert templates["declared_package"]["sections"] == [
        "Purpose",
        "Formal Identity",
        "Formal Access",
        "Formal Contract",
        "Formal Solution",
    ]

    roster = [
        identity(
            "FX-S-100@1",
            "project_manifest",
            id="C14",
            name="Foundation fixture",
        ),
        identity(
            "FX-S-101@1",
            "component_manifest",
            id="C213",
            name="Project Model",
            parent="C204",
        ),
        identity(
            "FX-S-102@1",
            "component_manifest",
            id="C218",
            name="Atom Revision Lifecycle Tools",
            parent="C205",
        ),
        identity(
            "FX-S-113@1",
            "component_manifest",
            id="C204",
            name="Processors",
            parent="C14",
            parameters={
                "order": {"ordered": True, "number": 3},
                "execution": "In-Process",
            },
        ),
        identity(
            "FX-S-114@1",
            "component_manifest",
            id="C205",
            name="Tools",
            parent="C14",
        ),
        {
            **identity(
                "FX-S-103@1",
                "declared_package_manifest",
                id="EP1",
                name="build_model",
                owner="C213",
            ),
            **declare_endpoint("build_model"),
        },
        {
            **identity(
                "FX-S-104@1",
                "declared_package_manifest",
                id="EP2",
                name="atom_lifecycle_create_update_atom",
                owner="C218",
            ),
            **declare_endpoint(
                "atom_lifecycle_create_update_atom", wrong_solution=True
            ),
        },
        {
            **identity(
                "FX-S-105@1",
                "declared_package_manifest",
                id="EP3",
                name="atom_lifecycle_change_atom_status",
                owner="C218",
            ),
            **declare_endpoint(
                "atom_lifecycle_change_atom_status",
                ("C218", "atom_lifecycle_create_update_atom"),
            ),
        },
        identity(
            "FX-S-120@1",
            "component_manifest",
            id="C220",
            name="Missing Order Number",
            parent="C14",
            parameters={"order": {"ordered": True}, "execution": "In-Process"},
        ),
        identity(
            "FX-S-124@1",
            "component_manifest",
            id="C224",
            name="Missing Ordered",
            parent="C14",
            parameters={"order": {}, "execution": "In-Process"},
        ),
        identity(
            "FX-S-125@1",
            "component_manifest",
            id="C225",
            name="Unexpected Number",
            parent="C14",
            parameters={
                "order": {"ordered": False, "number": 3},
                "execution": "In-Process",
            },
        ),
        identity(
            "FX-S-121@1",
            "component_manifest",
            id="C221",
            name="Child",
            parent="C220",
        ),
        identity(
            "FX-S-122@1",
            "component_manifest",
            id="C222",
            name="Grandchild",
            parent="C221",
        ),
        identity(
            "FX-S-123@1",
            "declared_package_manifest",
            id="EP20",
            name="Skipped Endpoint",
            owner="C222",
        ),
        {
            **identity(
                "FX-S-106@1",
                "declared_package_manifest",
                id="EP4",
                name="draft_only",
                owner="C999",
            ),
            "status": "draft",
        },
    ]
    with TemporaryDirectory(prefix="canon-foundation-") as directory:
        database = Path(directory) / "project.duckdb"
        with duckdb.connect(str(database)) as connection:
            connection.execute("""
                CREATE SCHEMA atom_processor;
                CREATE SCHEMA canon;
                CREATE TABLE atom_processor.mrt_atoms (source VARCHAR PRIMARY KEY, manifest JSON NOT NULL);
            """)
            required_tables = {
                "mrt_model",
                "mrt_resolved_templates",
                "mrt_project",
                "mrt_components",
                "mrt_endpoints",
                "mrt_formal_spec",
            }
            owner_tables = {
                name: ddl
                for owner, name, is_view, ddl in definitions(
                    STUDIO_SPEC.parents[1]
                )
                if owner == "canon" and name in required_tables and not is_view
            }
            assert owner_tables.keys() == required_tables
            for ddl in owner_tables.values():
                connection.execute(ddl)
            connection.executemany(
                "INSERT INTO atom_processor.mrt_atoms VALUES (?, ?)",
                [
                    (manifest["source"], document(manifest))
                    for manifest in roster
                ],
            )
            connection.execute("BEGIN TRANSACTION")
            connection.execute(
                "INSERT INTO canon.mrt_model VALUES (?, ?)",
                [model_hash, model_text],
            )
            connection.executemany(
                "INSERT INTO canon.mrt_resolved_templates VALUES (?, ?, ?)",
                [
                    (name, model_hash, document(template))
                    for name, template in templates.items()
                ],
            )
            connection.execute("COMMIT")

            published_row = connection.execute(
                "SELECT basis, model FROM canon.mrt_model"
            ).fetchone()
            if published_row is None:
                raise ValueError("Published Model is missing")
            basis, published = published_row
            if basis != model_hash or digest(published) != basis:
                raise ValueError(
                    "Published Model does not match its content hash"
                )
            resolved = connection.execute(
                "SELECT template FROM canon.mrt_resolved_templates WHERE basis = ? ORDER BY id",
                [basis],
            ).fetchall()
            resolved_model = json.loads(published)
            resolved_model["templates"] = [
                json.loads(row[0]) for row in resolved
            ]
            if {
                row["id"]: row for row in resolved_model["templates"]
            } != templates:
                raise ValueError(
                    "Resolved Templates do not match the published Model"
                )
            active = [
                json.loads(row[0])
                for row in connection.execute(
                    "SELECT manifest FROM atom_processor.mrt_atoms ORDER BY source",
                ).fetchall()
            ]
            project, components, endpoints, warnings = compile_structure(
                resolved_model,
                active,
                query=lambda sql, parameters: connection.execute(
                    sql, parameters
                ).fetchall(),
            )
            assert project is not None
            assert set(components) == {"C204", "C205", "C213", "C218"}
            assert set(endpoints) == {"EP1", "EP2", "EP3"}
            assert {warning["source"] for warning in warnings} == {
                "FX-S-120@1",
                "FX-S-121@1",
                "FX-S-122@1",
                "FX-S-123@1",
                "FX-S-124@1",
                "FX-S-125@1",
            }
            structure_hash = digest(
                document([basis, project, components, endpoints])
            )
            connection.execute("BEGIN TRANSACTION")
            identity_basis = digest(
                document(
                    [
                        (row["source"], row["identity"])
                        for row in active
                        if row["status"] == "active"
                    ]
                )
            )
            connection.execute(
                "INSERT INTO canon.mrt_project (basis, model_basis, identity_basis, identity) VALUES (?, ?, ?, ?)",
                [
                    structure_hash,
                    model_hash,
                    identity_basis,
                    document(project),
                ],
            )
            connection.executemany(
                "INSERT INTO canon.mrt_components VALUES (?, ?, ?)",
                [
                    (key, structure_hash, document(row))
                    for key, row in components.items()
                ],
            )
            connection.executemany(
                "INSERT INTO canon.mrt_endpoints VALUES (?, ?, ?)",
                [
                    (key, structure_hash, document(row))
                    for key, row in endpoints.items()
                ],
            )
            connection.execute("COMMIT")

            try:
                compile_structure({**resolved_model, "templates": []}, active)
            except ValueError as error:
                message = str(error)
                assert message == (
                    "Canonical structure_model Template project_declaration "
                    "differs from the published Model"
                ), message
            else:
                raise AssertionError(
                    "Accepted an inconsistent published Model"
                )
            controls = (
                (
                    "unknown component parent",
                    resolved_model,
                    [
                        *active,
                        identity(
                            "FX-S-107@1",
                            "component_manifest",
                            id="C215",
                            name="Orphan",
                            parent="C999",
                        ),
                    ],
                    "FX-S-107@1",
                ),
                (
                    "component parent cycle",
                    resolved_model,
                    [
                        *active,
                        identity(
                            "FX-S-108@1",
                            "component_manifest",
                            id="C216",
                            name="Cycle",
                            parent="C216",
                        ),
                    ],
                    "FX-S-108@1",
                ),
                (
                    "unknown Endpoint owner",
                    resolved_model,
                    [
                        *active,
                        identity(
                            "FX-S-109@1",
                            "declared_package_manifest",
                            id="EP5",
                            name="Wrong owner",
                            owner="C999",
                        ),
                    ],
                    "FX-S-109@1",
                ),
                (
                    "carrier owner disagrees with Endpoint Identity",
                    resolved_model,
                    [
                        *active,
                        {
                            **identity(
                                "FX-S-126@1",
                                "declared_package_manifest",
                                id="EP8",
                                name="Wrong carrier",
                                owner="C213",
                            ),
                            "carrier_parent": "C218",
                        },
                    ],
                    "FX-S-126@1",
                ),
                (
                    "missing Endpoint owner",
                    resolved_model,
                    [
                        *active,
                        identity(
                            "FX-S-112@1",
                            "declared_package_manifest",
                            id="EP7",
                            name="Missing owner",
                        ),
                    ],
                    "FX-S-112@1",
                ),
                (
                    "duplicate Endpoint identity",
                    resolved_model,
                    [
                        *active,
                        identity(
                            "FX-S-110@1",
                            "declared_package_manifest",
                            id="EP1",
                            name="Duplicate",
                            owner="C213",
                        ),
                    ],
                    "FX-S-110@1",
                ),
                (
                    "Contract content passed as Identity",
                    resolved_model,
                    [
                        *active,
                        identity(
                            "FX-S-111@1",
                            "declared_package_manifest",
                            id="EP6",
                            name="Mixed",
                            owner="C213",
                            contract="not an Identity field",
                        ),
                    ],
                    "FX-S-111@1",
                ),
            )
            warning_controls = [
                {
                    "case": "missing Project Model template",
                    "source": "FX-S-100@1",
                    "diagnostic": message,
                }
            ]
            for label, candidate_model, candidate_roster, source in controls:
                (
                    candidate_project,
                    candidate_components,
                    candidate_endpoints,
                    messages,
                ) = compile_structure(
                    candidate_model,
                    candidate_roster,
                )
                (diagnostic,) = (
                    warning
                    for warning in messages
                    if warning["source"] == source
                )
                assert (
                    candidate_project,
                    candidate_components,
                    candidate_endpoints,
                ) == (project, components, endpoints), label
                warning_controls.append({"case": label, **diagnostic})

        with duckdb.connect(str(database), read_only=True) as reader:
            assert reader.execute(
                "SELECT basis FROM canon.mrt_model"
            ).fetchall() == [(model_hash,)]
            assert reader.execute(
                "SELECT basis, model_basis, identity_basis FROM canon.mrt_project"
            ).fetchall() == [
                (structure_hash, model_hash, identity_basis),
            ]
            assert reader.execute(
                "SELECT id, basis FROM canon.mrt_endpoints ORDER BY id"
            ).fetchall() == [
                (key, structure_hash) for key in sorted(endpoints)
            ]
        contract_comparison = projection_controls = None
        formal_specs = formal_spec_warnings = spec_controls = rebuild_trace = (
            direct_component
        ) = None
        if lean is not None:
            contract_comparison, projection_controls = compare_contracts(
                database,
                Path(directory),
                lean,
                model_hash,
                structure_hash,
                package,
            )
            (
                formal_specs,
                formal_spec_warnings,
                spec_controls,
                rebuild_trace,
                direct_component,
            ) = publish_formal_specs(
                database,
                Path(directory),
                lean,
                model_hash,
                structure_hash,
            )
    return {
        "model_basis": model_hash,
        "structure_basis": structure_hash,
        "identity_basis": identity_basis,
        "project": project,
        "components": components,
        "endpoints": endpoints,
        "templates": len(templates),
        "warnings": warnings,
        "warning_controls": warning_controls,
        "contract_comparison": contract_comparison,
        "projection_controls": projection_controls,
        "formal_specs": formal_specs,
        "direct_component": direct_component,
        "formal_spec_warnings": formal_spec_warnings,
        "formal_spec_controls": spec_controls,
        "rebuild_trace": rebuild_trace,
        "compiler_source_units": source_bindings(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "model",
        type=Path,
        help="JSON export produced by the Lean Model verifier",
    )
    parser.add_argument(
        "receipt",
        type=Path,
        help="New file for the verified Model and Structure basis",
    )
    parser.add_argument(
        "--lean",
        type=Path,
        help="Compare the compiled Endpoint Contracts after publishing Structure",
    )
    parser.add_argument(
        "--package",
        type=Path,
        help="Verified C213 package for the Lean checks",
    )
    args = parser.parse_args()
    result = verify(
        args.model, args.lean.resolve() if args.lean else None, args.package
    )
    with args.receipt.open("x") as output:
        json.dump(result, output, indent=2)
        output.write("\n")


if __name__ == "__main__":
    main()
