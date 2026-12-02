"""Publish the admitted Model and Structure for read-only lifecycle SQL."""

import json
from hashlib import sha256
from pathlib import Path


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
    return json.dumps(model)


def structure_matches_catalog(connection, selection):
    """Compare Structure with the last committed lifecycle publication."""
    snapshot = selection.structure_snapshot
    if snapshot is None:
        return False
    exists = connection.execute(
        "SELECT count(*) FROM duckdb_tables() "
        "WHERE database_name = current_database() AND schema_name = 'main' "
        "AND table_name = 'int_lifecycle_generation'"
    ).fetchone()[0]
    if not exists:
        return False
    rows = connection.execute(
        "SELECT structure FROM main.int_lifecycle_generation"
    ).fetchall()
    try:
        return (
            len(rows) == 1
            and isinstance(rows[0][0], str)
            and rows[0][0].encode("utf-8") == snapshot.read_bytes()
        )
    except OSError, UnicodeError:
        return False


def publish_lifecycle_catalog(connection, pin, selection):
    """Publish the admitted binding in the catalog shared by all sessions."""
    snapshot = selection.structure_snapshot
    if pin is None or snapshot is None:
        return
    structure = snapshot.read_bytes()
    decoded = json.loads(structure)
    if (
        decoded["model_sha256"] != pin[1]
        or decoded["project"]["sha256"] != selection.manifest_sha256
    ):
        raise ValueError(
            "Lifecycle Structure differs from the Project binding"
        )
    generation = sha256(pin[2].encode("ascii") + structure).hexdigest()
    unchanged = connection.execute(
        "SELECT count(*) FROM duckdb_tables() "
        "WHERE database_name = current_database() AND schema_name = 'main' "
        "AND table_name = 'int_lifecycle_generation'"
    ).fetchone()[0] and connection.execute(
        "SELECT id FROM main.int_lifecycle_generation"
    ).fetchone() == (generation,)
    if unchanged:
        return
    connection.execute(
        "CREATE OR REPLACE TABLE main.int_lifecycle_generation AS "
        "SELECT ?::VARCHAR AS id, ?::VARCHAR AS model, ?::VARCHAR AS structure",
        [generation, _model(pin), structure.decode("utf-8")],
    )
    connection.execute(
        "CREATE OR REPLACE TABLE main.mrt_project_structure "
        "(component_id VARCHAR, parent VARCHAR, source_path VARCHAR, "
        "fields VARCHAR, component_extra VARCHAR, ref VARCHAR, sha256 VARCHAR)"
    )
    components = {"C00": decoded["project"], **decoded["components"]}
    connection.executemany(
        "INSERT INTO main.mrt_project_structure VALUES (?, ?, ?, ?, ?, ?, ?)",
        [
            (
                cid,
                item.get("parent"),
                item.get("source_path"),
                json.dumps(item.get("fields", {})),
                json.dumps({"spec_directory": item.get("spec_directory")}),
                item["ref"],
                item["sha256"],
            )
            for cid, item in components.items()
        ],
    )
