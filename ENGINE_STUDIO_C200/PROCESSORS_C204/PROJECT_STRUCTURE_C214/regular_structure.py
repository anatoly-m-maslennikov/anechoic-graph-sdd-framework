"""C214: build and publish from a pinned native Model and identity snapshot."""

import json
from hashlib import sha256

from pydantic import ConfigDict, InstanceOf
from pydantic.dataclasses import dataclass

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    AdmissionContext,
    BatchAdmissionContext,
    C209Adapter,
    Connection,
)

from .structure_engine__shared import compile_structure
from .typed_component_identity import decode_typed_component
from .typed_endpoint_identity import decode_typed_endpoint
from .typed_import_identity import decode_typed_import

SNAPSHOT = """
WITH identities AS (
  SELECT "Header.Identity.ID" AS atom_id, "Header.Carrier.File.path" AS source,
         "Header.Directive.Template" AS template,
         "Content.Formal Identity" AS formal_identity, "Content.Formal Endpoints" AS formal_endpoints,
         (SELECT r.target FROM atom_processor.int_parsed_atom_relations r
          WHERE r.source = a."Header.Identity.ID" AND r.source_version = a."Header.Revision.version"
            AND r.relation = 'IS_CONTAINED_BY') AS carrier_parent
  FROM atom_processor.mrt_atoms a
  WHERE "Header.Revision.status" = 'active' AND "Header.Directive.Template" IN
    ('project_declaration', 'component_declaration', 'declared_package', 'import_declaration')
), images AS (
  SELECT (SELECT to_json(list(m ORDER BY m.basis))::VARCHAR FROM
           (SELECT basis, model::VARCHAR AS model FROM canon.mrt_model) m) AS models,
         (SELECT to_json(list(i ORDER BY i.source))::VARCHAR FROM identities i) AS declarations,
         (SELECT coalesce(to_json(list(h ORDER BY h.id, h.section)), '[]'::JSON)::VARCHAR
          FROM (SELECT v.id, v.version, v.section, v.hash FROM atom_processor.mrt_current_hashes v
                WHERE v.section IN ('identity', 'formal_endpoints')
                  AND EXISTS (SELECT 1 FROM identities i WHERE i.atom_id = v.id)) h) AS hashes
), expected AS (SELECT ?::BOOLEAN AS guarded, ?::VARCHAR AS models, ?::VARCHAR AS declarations, ?::VARCHAR AS hashes)
SELECT CASE WHEN NOT guarded THEN images.models ELSE NULL END,
       CASE WHEN NOT guarded THEN images.declarations ELSE NULL END,
       CASE WHEN NOT guarded THEN images.hashes ELSE NULL END,
       CASE WHEN NOT guarded OR (sha256(images.models) IS NOT DISTINCT FROM expected.models
           AND sha256(images.declarations) IS NOT DISTINCT FROM expected.declarations
           AND sha256(images.hashes) IS NOT DISTINCT FROM expected.hashes)
         THEN true ELSE error('C214 Model or identity inputs changed') END
FROM images CROSS JOIN expected
"""


def document(value):
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def decode(text):
    try:
        return json.loads(text)
    except (TypeError, ValueError) as error:
        raise ValueError("Invalid C214 JSON input") from error


def _require_retained_parent(row, expected, label):
    if "carrier_parent" in row and row["carrier_parent"] != expected:
        raise ValueError(
            f"C214 typed {label} differs from retained containment at {row['source']}"
        )


def identity_row(row):
    template = row["template"]
    if (
        not isinstance(row["formal_identity"], str)
        or row["formal_endpoints"] is not None
    ):
        raise ValueError(
            f"Unsupported C214 authored identity or endpoint layout at {row['source']}"
        )
    body = row["formal_identity"].strip()
    if template == "import_declaration" and body.startswith(
        "```lean\nimport ImportManifest\n"
    ):
        return {
            "source": row["source"],
            "status": "active",
            "template": template,
            "carrier_parent": row.get("carrier_parent"),
            "identity": decode_typed_import(
                body, row.get("carrier_parent"), row["source"]
            ),
        }
    names = {
        "project_declaration": ("projectIdentity", "projectStartupSettings"),
        "component_declaration": ("componentIdentity", "componentPlacement"),
        "declared_package": ("endpointIdentity", "endpointPlacement"),
    }
    if template not in names:
        raise ValueError(
            f"Unsupported C214 identity layout for {row['source']}"
        )
    primary, companion = names[template]
    opening = f"```lean\nimport Lean\n\nopen Lean\n\ndef {primary} : Lean.Json := json% "
    direct = []
    if body.startswith(opening) and body.endswith("\n```"):
        literal, separator, extra = body[len(opening) : -4].partition(
            f"\n\ndef {companion} : Lean.Json := json% "
        )
        if separator:
            decode(extra)
        identity = decode(literal)
    elif template == "declared_package":
        identity = decode_typed_endpoint(body, row["source"])
        _require_retained_parent(row, identity["owner"], "Endpoint owner")
    elif template == "component_declaration":
        identity, direct = decode_typed_component(body, row["source"])
        _require_retained_parent(row, identity["parent"], "Component parent")
    else:
        raise ValueError(
            f"Expected a literal C214 identity at {row['source']}"
        )
    result = {
        "source": row["source"],
        "status": "active",
        "template": template,
        "identity": identity,
    }
    if direct:
        result["direct_endpoints"] = direct
    return result


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class StructureCommit:
    model_basis: str
    structure_basis: str
    identity_basis: str
    transaction: str
    writer: InstanceOf[Connection]
    server_instance: str
    commit_id: str


def structure_statements(
    snapshot, model_basis, identity_basis, structure_basis, compiled
):
    project, components, endpoints = compiled
    writes = [(SNAPSHOT, [True, *(digest(payload) for payload in snapshot)])]
    writes.extend(
        (sql, [])
        for sql in (
            "DELETE FROM canon.mrt_endpoints",
            "DELETE FROM canon.mrt_components",
            "DELETE FROM canon.mrt_project",
            "DELETE FROM canon.ops_structure_applied",
        )
    )
    writes.append(
        (
            "INSERT INTO canon.mrt_project (basis,model_basis,identity_basis,identity) VALUES (?,?,?,?::JSON)",
            [structure_basis, model_basis, identity_basis, document(project)],
        )
    )
    for sql, rows in (
        (
            "INSERT INTO canon.mrt_components (id,basis,identity) VALUES (?,?,?::JSON)",
            components,
        ),
        (
            "INSERT INTO canon.mrt_endpoints (id,basis,identity) VALUES (?,?,?::JSON)",
            endpoints,
        ),
    ):
        writes.extend(
            (sql, [identifier, structure_basis, document(identity)])
            for identifier, identity in sorted(rows.items())
        )
    writes.extend(
        (
            "INSERT INTO canon.ops_structure_applied (id,version,section,hash) VALUES (?,?,?,?)",
            [row["id"], row["version"], row["section"], row["hash"]],
        )
        for row in decode(snapshot[2])
    )
    return writes


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class StructureStore:
    reader_adapter: InstanceOf[C209Adapter]
    reader: InstanceOf[Connection]
    read: InstanceOf[AdmissionContext]
    writer_adapter: InstanceOf[C209Adapter]
    writer: InstanceOf[Connection]
    publish: InstanceOf[BatchAdmissionContext]

    def verify(self):
        scope = (
            "project",
            "runtime",
            "instance_id",
            "database",
            "storage_id",
            "original_component",
        )
        if (
            self.reader.original_component != "C214"
            or self.publish.operation != "compileStructure"
            or self.reader_adapter._server_instance
            != self.writer_adapter._server_instance
            or self.read.target != self.publish.target
            or self.read.operation != "read_sql"
            or any(
                getattr(self.reader, key) != getattr(member, key)
                for member in (self.writer, self.read, self.publish)
                for key in scope
            )
        ):
            raise ValueError(
                "C214 needs its issued reader, writer and publication grant on one Project database"
            )
        self.reader_adapter._check_handle(self.reader, "RO")
        self.writer_adapter._check_handle(self.writer, "RW")
        self.reader_adapter._execute_context(self.read)
        self.writer_adapter._execute_batch_context(self.publish)


def publish_structure(store, invocation, expected_model_basis):
    """Read and compile once. Propagate a refused or unknown write without retry."""
    store.verify()
    ((models, identities, hashes, verified),) = store.reader_adapter.read_sql(
        store.reader,
        f"{invocation}/inputs",
        SNAPSHOT,
        [False, None, None, None],
        context=store.read,
    )["data"]["rows"]
    if verified is not True:
        raise ValueError("Invalid C214 snapshot reply")
    snapshot = (models, identities, hashes)
    if not models or not identities:
        raise ValueError(
            "C214 needs the published Model and Project identities"
        )
    (model,) = decode(models)
    if model["basis"] != expected_model_basis:
        raise ValueError(
            "C214 input Model does not match the admitted publication basis"
        )
    rows = [identity_row(row) for row in decode(identities)]
    project, components, endpoints, warnings = compile_structure(
        decode(model["model"]), rows
    )
    if project is None or warnings:
        raise ValueError(
            f"C214 cannot publish incomplete Structure: {warnings}"
        )
    identity_basis = digest(identities)
    basis = digest(
        document([expected_model_basis, project, components, endpoints])
    )
    statements = structure_statements(
        snapshot,
        expected_model_basis,
        identity_basis,
        basis,
        (project, components, endpoints),
    )
    transaction = f"{invocation}/structure"
    reply = store.writer_adapter.write_sql(
        store.writer,
        transaction,
        transaction,
        statements=statements,
        batch_context=store.publish,
    )
    return StructureCommit(
        expected_model_basis,
        basis,
        identity_basis,
        transaction,
        store.writer,
        store.writer_adapter._server_instance,
        reply["outcome"]["commit_id"],
    )
