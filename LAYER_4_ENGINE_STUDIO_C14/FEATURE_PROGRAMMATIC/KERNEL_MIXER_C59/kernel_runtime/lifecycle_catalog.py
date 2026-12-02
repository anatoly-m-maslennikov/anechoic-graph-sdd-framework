"""Publish the admitted Model and Structure for read-only lifecycle SQL."""

import json
from hashlib import sha256
from pathlib import Path

from pydantic import TypeAdapter
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    NativeProjectSelection,
)

from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    formal_spec_request,
)

from .formal_rebuild_store import publish_formal_result, read_formal_rename


def _model(pin):
    directory, fingerprint, digest = pin
    root = Path(directory)
    raw = (root / "model.json").read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError("Lifecycle Model descriptor changed")
    model = json.loads(raw)
    if model["model_sha256"] != fingerprint:
        raise ValueError("Lifecycle Model fingerprint changed")
    if "module_sources" not in model:
        sources = {}
        for name, source_digest in model["modules"].items():
            if Path(name).name != name or not name.endswith(".py"):
                raise ValueError("Invalid lifecycle Model module name")
            raw = (root / "anechoic_runtime_model" / name).read_bytes()
            if sha256(raw).hexdigest() != source_digest:
                raise ValueError("Lifecycle Model module changed")
            sources[name] = raw.decode("utf-8")
        model["module_sources"] = sources
    return model


def structure_matches_catalog(connection, selection):
    """Compare Structure with the last committed lifecycle publication."""
    snapshot = selection.structure_snapshot
    if snapshot is None:
        return False
    if not connection.execute(
        "SELECT 1 FROM duckdb_tables() "
        "WHERE database_name = current_database() AND schema_name = 'ontology' "
        "AND table_name = 'applicable_model'"
    ).fetchone():
        return False
    rows = connection.execute(
        "SELECT structure, instance_id, manifest_ref, manifest_sha256 "
        "FROM ontology.applicable_model"
    ).fetchmany(2)
    try:
        return (
            len(rows) == 1
            and rows[0][1:]
            == (
                selection.instance_id,
                selection.manifest_ref,
                selection.manifest_sha256,
            )
            and isinstance(rows[0][0], str)
            and rows[0][0].encode("utf-8") == snapshot.read_bytes()
        )
    except OSError, UnicodeError:
        return False


def save_restart_selection(connection, selection):
    if not isinstance(selection, NativeProjectSelection):
        return
    connection.execute("CREATE SCHEMA IF NOT EXISTS ops")
    connection.execute(
        "CREATE TABLE IF NOT EXISTS ops.formal_bootstrap_binding ("
        "instance_id VARCHAR PRIMARY KEY, selection VARCHAR NOT NULL)"
    )
    connection.execute(
        "INSERT OR REPLACE INTO ops.formal_bootstrap_binding VALUES (?, ?)",
        [
            selection.instance_id,
            TypeAdapter(NativeProjectSelection).dump_json(selection).decode(),
        ],
    )


def publish_lifecycle_catalog(connection, pin, selection):
    """Publish the admitted catalog and return the compiler candidate digest."""
    snapshot = selection.structure_snapshot
    if pin is None or snapshot is None:
        return
    structure = snapshot.read_bytes()
    decoded = json.loads(structure)
    if (
        decoded["model_sha256"] != pin[1]
        or decoded["project"]["sha256"] != selection.manifest_sha256
        or decoded["project"]["ref"] != selection.manifest_ref
    ):
        raise ValueError(
            "Lifecycle Structure differs from the Project binding"
        )
    model = _model(pin)
    model.pop("framework_status_authority", None)
    framework = None
    if "declarations" in model and model["declarations"] is None:
        try:
            framework = formal_spec_request(
                "read_reviewed_status_authority",
                control_root=str(selection.control_root),
                model=model,
            )
        except (ValueError, RuntimeError):
            # A missing Status authority cannot suppress ordinary lifecycle reads.
            pass
    identity = sha256(pin[2].encode("ascii") + structure)
    candidate_sha256 = identity.hexdigest()
    if framework is not None:
        model["framework_status_authority"] = framework
        identity.update(json.dumps(framework, sort_keys=True).encode("utf-8"))
    generation = identity.hexdigest()
    published = connection.execute(
        "SELECT 1 FROM duckdb_tables() "
        "WHERE database_name = current_database() AND schema_name = 'ontology' "
        "AND table_name = 'applicable_model'"
    ).fetchone()
    if published:
        prior = connection.execute(
            "SELECT id, instance_id FROM ontology.applicable_model"
        ).fetchone()
        if prior is not None and prior[1] != selection.instance_id:
            raise ValueError("Lifecycle Project instance changed")
        if prior == (generation, selection.instance_id):
            return candidate_sha256

    connection.execute("CREATE SCHEMA IF NOT EXISTS ontology")
    connection.execute("CREATE SCHEMA IF NOT EXISTS mrt")
    connection.execute(
        "CREATE OR REPLACE TABLE ontology.applicable_model AS SELECT "
        "?::VARCHAR AS id, ?::VARCHAR AS model, ?::VARCHAR AS structure, "
        "?::VARCHAR AS instance_id, ?::VARCHAR AS manifest_ref, "
        "?::VARCHAR AS manifest_sha256, ?::VARCHAR AS model_sha256, "
        "?::VARCHAR AS project_root, ?::VARCHAR AS host_root, "
        "?::VARCHAR AS control_root, ?::VARCHAR AS manifest_path",
        [
            generation,
            json.dumps(model),
            structure.decode("utf-8"),
            selection.instance_id,
            selection.manifest_ref,
            selection.manifest_sha256,
            pin[1],
            str(selection.root),
            str(getattr(selection, "host_root", None) or selection.root),
            selection.control_root.relative_to(selection.root).as_posix(),
            selection.manifest_path.relative_to(selection.root).as_posix(),
        ],
    )
    connection.execute(
        "CREATE OR REPLACE TABLE mrt.project_structure "
        "(component_id VARCHAR, parent VARCHAR, source_path VARCHAR, "
        "fields VARCHAR, component_extra VARCHAR, ref VARCHAR, sha256 VARCHAR, "
        "generation VARCHAR NOT NULL)"
    )
    components = {"C00": decoded["project"], **decoded["components"]}
    connection.executemany(
        "INSERT INTO mrt.project_structure VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (
                cid,
                item.get("parent"),
                item.get("source_path"),
                json.dumps(item.get("fields", {})),
                json.dumps(
                    {
                        "spec_directory": item.get("spec_directory"),
                        **(
                            {
                                "intended_spec_directory": item[
                                    "intended_spec_directory"
                                ]
                            }
                            if "intended_spec_directory" in item
                            else {}
                        ),
                    }
                ),
                item["ref"],
                item["sha256"],
                generation,
            )
            for cid, item in components.items()
        ],
    )
    if not publish_status_authority_view(connection):
        connection.execute(
            "CREATE OR REPLACE VIEW main.int_lifecycle_generation AS "
            "SELECT id, model, json_merge_patch(structure, "
            "json_object('status_authority', NULL))::VARCHAR AS structure "
            "FROM ontology.applicable_model"
        )
    connection.execute(
        "CREATE OR REPLACE VIEW main.mrt_project_structure AS SELECT "
        "component_id, parent, source_path, fields, component_extra, ref, sha256 "
        "FROM mrt.project_structure"
    )
    return candidate_sha256


def publish_status_authority_view(connection):
    """Expose committed Current authority through the existing catalog read."""
    if (
        connection.execute(
            "SELECT count(*) FROM duckdb_tables() WHERE database_name = current_database() AND "
            "(schema_name, table_name) IN (('ontology', 'applicable_model'), "
            "('ops', 'source_generations'), ('src', 'atom_carriers'), ('stg', 'atoms'))"
        ).fetchone()[0]
        != 4
    ):
        return False
    connection.execute("""
        CREATE OR REPLACE VIEW main.int_lifecycle_generation AS
        SELECT g.id, g.model, json_merge_patch(g.structure, json_object(
            'status_authority', CASE WHEN s.generation IS NOT NULL THEN json_object(
                'instance', g.instance_id, 'root', g.project_root,
                'host_root', g.host_root, 'control', g.control_root,
                'manifest_ref', g.manifest_ref, 'manifest_sha256', g.manifest_sha256,
                'manifest_path', g.manifest_path, 'policy', 'direct_atom_status',
                'model_sha256', g.model_sha256, 'source_generation', s.generation::VARCHAR,
                'framework', json_extract(g.model, '$.framework_status_authority'),
                'specifications', (
                    SELECT list(struct_pack(
                        atom_id := a.atom_id, ref := a.exact_ref, path := a.relative_path,
                        sha256 := f.sha256, admitted := a.admitted
                    ) ORDER BY a.relative_path)
                    FROM stg.atoms a LEFT JOIN src.atom_carriers f USING (relative_path)
                    WHERE a.status_group = 'Current'
                      AND a.atom_id IN ('AN-S-1604', 'AN-S-1831', 'AN-S-2125', 'AN-S-4913', 'AN-S-4914')
                )
            ) END
        ))::VARCHAR AS structure
        FROM ontology.applicable_model g
        LEFT JOIN ops.source_generations s ON s.scope = 'atoms'
            AND s.manifest_sha256 = g.manifest_sha256 AND s.model_sha256 = g.model_sha256
    """)
    return True


def _confirm_formal_destination(writer, job, selection):
    if job.rebuilder != "structure_refresh":
        return
    rename = read_formal_rename(writer, job.project, job.scope)
    if rename is None:
        return
    destination = Path(rename[2]).relative_to(selection.control_relative)
    rows = writer.execute(
        """
        SELECT c.component_id
        FROM mrt.project_structure c
        JOIN stg.atoms row ON row.relative_path = ? || c.source_path
            AND row.exact_ref = c.ref AND row.admitted
        JOIN src.atom_carriers carrier ON carrier.relative_path = row.relative_path
            AND carrier.sha256 = c.sha256
        WHERE c.component_id = ?
          AND json_extract_string(c.component_extra, '$.spec_directory') = ?
          AND json_extract_string(c.component_extra, '$.intended_spec_directory') = ?
          AND EXISTS (
              SELECT 1 FROM stg.atoms member
              WHERE member.admitted AND starts_with(member.relative_path, ?)
          )
        """,
        [
            selection.control_relative.as_posix() + "/",
            job.scope,
            destination.as_posix(),
            destination.as_posix(),
            rename[2] + "/",
        ],
    ).fetchall()
    if rows != [(job.scope,)]:
        raise ValueError(
            "Formal rename destination lacks the staged Component identity"
        )


def publish_formal_catalog(
    connection,
    job,
    pin,
    selection,
    publish_dependents,
    *,
    realization_generation=None,
    include_structure=False,
):
    """Switch the durable binding and dependent projections in the owner's transaction."""
    if (
        selection.instance_id != job.project
        or pin is None
        or selection.structure_snapshot is None
    ):
        raise ValueError(
            "Formal catalog candidate differs from its Project binding"
        )

    def admit(writer):
        candidate_sha256 = publish_lifecycle_catalog(writer, pin, selection)
        _confirm_formal_destination(writer, job, selection)
        return candidate_sha256 if publish_dependents(writer) is True else None

    return publish_formal_result(
        connection,
        job,
        admit,
        realization_generation=realization_generation,
        include_structure=include_structure,
    )
