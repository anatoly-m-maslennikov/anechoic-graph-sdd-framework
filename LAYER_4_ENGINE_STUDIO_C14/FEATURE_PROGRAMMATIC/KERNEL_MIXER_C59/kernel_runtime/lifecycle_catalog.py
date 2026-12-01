"""Publish the admitted Model and Structure for read-only lifecycle SQL."""

import json
import logging
from hashlib import sha256
from pathlib import Path

import anyio
from starlette.responses import JSONResponse
from starlette.routing import Route

from ..errors import QueryExecutionError, WorkbenchUnavailableError


_LOG = logging.getLogger(__name__)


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


def publish_lifecycle_catalog(connection, pin, selection):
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
        "SELECT count(*) FROM duckdb_tables() WHERE temporary "
        "AND table_name = 'int_lifecycle_generation'"
    ).fetchone()[0] and connection.execute(
        "SELECT id FROM main.int_lifecycle_generation"
    ).fetchone() == (generation,)
    if unchanged:
        return
    connection.execute(
        "CREATE OR REPLACE TEMP TABLE int_lifecycle_generation AS "
        "SELECT ?::VARCHAR AS id, ?::VARCHAR AS model, ?::VARCHAR AS structure",
        [generation, _model(pin), structure.decode("utf-8")],
    )
    connection.execute(
        "CREATE OR REPLACE TEMP TABLE mrt_project_structure "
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


def select_lifecycle_rows(owner, sql):
    with owner._interface_lock:
        store = owner._owner()
        with store._lock:
            store._admit(sql)
            connection = store._connection
            connection.execute("BEGIN TRANSACTION READ ONLY")
            try:
                return connection.execute(sql).fetchall()
            finally:
                connection.execute("ROLLBACK")


def lifecycle_sql_route(owner, instance_id):
    async def database_read(request):
        try:
            value = await request.json()
            if (
                not isinstance(value, dict)
                or set(value) != {"instance_id", "sql"}
                or value["instance_id"] != instance_id
            ):
                raise ValueError("Invalid lifecycle SQL binding")
            rows = await anyio.to_thread.run_sync(
                select_lifecycle_rows, owner, value["sql"]
            )
            return JSONResponse({"result": {"rows": rows}})
        except (ValueError, QueryExecutionError) as error:
            code, message = "query_error", str(error)
        except RuntimeError, WorkbenchUnavailableError:
            code, message = (
                "workbench_unavailable",
                "Lifecycle SQL unavailable",
            )
        except Exception:
            _LOG.exception("Kernel lifecycle SQL failed")
            code, message = "query_error", "Lifecycle SQL failed"
        return JSONResponse({"error": {"code": code, "message": message}})

    return Route("/database/read", database_read, methods=["POST"])
