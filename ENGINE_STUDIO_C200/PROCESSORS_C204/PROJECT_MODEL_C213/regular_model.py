"""Native C213 publication for the extension-free Project MVP."""

import json
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from pydantic import ConfigDict, InstanceOf
from pydantic.dataclasses import dataclass

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    AdmissionContext,
    BatchAdmissionContext,
    C209Adapter,
    Connection,
)

from .lean_engine.model_build_receipt import require_model_build

MODEL_COMPILER = Path(__file__).resolve().parent / "lean_engine/verify.py"

INPUTS = """
WITH selected AS (
    SELECT count(*) AS models, min(basis) AS basis, min(sha256(model::VARCHAR)) AS model_hash
    FROM canon.mrt_model
), templates AS (
    SELECT count(*) AS templates, count(*) FILTER (WHERE t.basis = s.basis) AS matching,
           sha256(coalesce(to_json(list(to_json(t) ORDER BY id)), '[]'::JSON)::VARCHAR) AS template_hash
    FROM canon.mrt_resolved_templates t CROSS JOIN selected s
), inputs AS (
    SELECT (SELECT count(*) FROM atom_processor.mrt_atoms
            WHERE "Header.Directive.Template" IN ('model_declaration', 'project_model_declaration')
               OR "Header.Identity.Role" = 'Project Config') AS extensions,
           (SELECT count(*) FROM atom_processor.ops_parse_atom_issues) AS issues,
           (SELECT count(*) FROM atom_processor.mrt_atoms
            WHERE "Header.Directive.Template" = 'project_declaration'
              AND "Header.Revision.status" = 'active') AS roots,
           (SELECT sha256(to_json(list(row_hash ORDER BY row_hash))::VARCHAR)
            FROM (SELECT sha256(to_json(a)::VARCHAR) AS row_hash FROM atom_processor.mrt_atoms a)) AS atom_hash
), snapshot AS (
    SELECT *, sha256(to_json([template_hash, atom_hash])::VARCHAR) AS fingerprint
    FROM selected CROSS JOIN templates CROSS JOIN inputs
), expected AS (SELECT ?::VARCHAR AS basis, ?::VARCHAR AS fingerprint)
SELECT CASE WHEN models = 1 AND snapshot.basis = expected.basis AND model_hash = snapshot.basis AND roots = 1
            AND templates > 0 AND templates = matching AND extensions = 0 AND issues = 0
            AND (expected.fingerprint IS NULL OR snapshot.fingerprint = expected.fingerprint)
       THEN snapshot.fingerprint ELSE error('C213 bootstrap basis or clean extension-free Project snapshot changed') END
FROM snapshot CROSS JOIN expected
"""


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class ModelStore:
    reader_adapter: InstanceOf[C209Adapter]
    reader: InstanceOf[Connection]
    read: InstanceOf[AdmissionContext]
    writer_adapter: InstanceOf[C209Adapter]
    writer: InstanceOf[Connection]
    publish: InstanceOf[BatchAdmissionContext]

    def verify(self):
        attrs = (
            "project",
            "runtime",
            "instance_id",
            "database",
            "storage_id",
            "original_component",
        )
        if (
            self.reader.original_component != "C213"
            or self.publish.operation != "build_model"
            or self.read.operation != "read_sql"
            or self.read.target != self.publish.target
            or self.reader_adapter._server_instance
            != self.writer_adapter._server_instance
            or any(
                getattr(self.reader, key) != getattr(member, key)
                for member in (self.writer, self.read, self.publish)
                for key in attrs
            )
        ):
            raise ValueError(
                "C213 requires its own reader, writer, and build grant on one Project DB"
            )
        self.reader_adapter._check_handle(self.reader, "RO")
        self.writer_adapter._check_handle(self.writer, "RW")
        self.reader_adapter._execute_context(self.read)
        self.writer_adapter._execute_batch_context(self.publish)


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class ModelCommit:
    basis: str
    previous_basis: str
    transaction: str
    writer: InstanceOf[Connection]
    server_instance: str
    commit_id: str
    package_receipt: str | None = None


def compiled_publication(blueprint: Path, lean: Path, expected_basis: str):
    with TemporaryDirectory(prefix="c213-rebuild-") as scratch:
        root = Path(scratch)
        model, package = root / "model.json", root / "package"
        subprocess.run(
            [
                sys.executable,
                "-B",
                MODEL_COMPILER,
                lean,
                model,
                "--blueprint",
                blueprint,
                "--package-dir",
                package,
                "--compile-only",
            ],
            check=True,
        )
        version = subprocess.check_output(
            [lean, "--version"], text=True
        ).strip()
        receipt = require_model_build(model, package, version)
        raw = model.read_bytes()
        if (
            sha256(raw).hexdigest() != expected_basis
            or receipt["model_json_sha256"] != expected_basis
        ):
            raise ValueError(
                "Recompiled Canonical Model differs from the admitted bootstrap basis"
            )
    return decode_model(raw)


def decode_model(raw):
    try:
        return raw.decode("utf-8"), json.loads(raw)["templates"]
    except (UnicodeError, ValueError, KeyError) as error:
        raise ValueError(
            "The verified compiler did not emit a Model and Templates"
        ) from error


def rebuild_from_imports(
    blueprint: Path, lean: Path, basis: str, imports: tuple[Path, Path]
):
    with TemporaryDirectory(prefix="c213-canonical-imports-") as scratch:
        output = Path(scratch) / "rebuilt.json"
        subprocess.run(
            [
                sys.executable,
                "-B",
                MODEL_COMPILER,
                lean,
                output,
                "--blueprint",
                blueprint,
                "--verified-imports",
                *imports,
            ],
            check=True,
        )
        raw = output.read_bytes()
    if sha256(raw).hexdigest() != basis:
        raise ValueError(
            "Rebuilt Model does not match the admitted database basis"
        )
    return decode_model(raw)


def publish_model(
    store: ModelStore,
    invocation: str,
    basis: str,
    blueprint: Path,
    lean: Path,
    *,
    canonical_imports: tuple[Path, Path] | None = None,
) -> ModelCommit:
    store.verify()
    ((fingerprint,),) = store.reader_adapter.read_sql(
        store.reader,
        f"{invocation}/inputs",
        INPUTS,
        [basis, None],
        context=store.read,
    )["data"]["rows"]
    if canonical_imports is None:
        model, templates = compiled_publication(blueprint, lean, basis)
    else:
        model, templates = rebuild_from_imports(
            blueprint, lean, basis, canonical_imports
        )
    writes = [
        (INPUTS, [basis, fingerprint]),
        ("DELETE FROM canon.mrt_resolved_templates", []),
        ("DELETE FROM canon.mrt_model", []),
        ("DELETE FROM canon.ops_model_applied", []),
        (
            "INSERT INTO canon.mrt_model (basis,model) VALUES (?,?::JSON)",
            [basis, model],
        ),
    ]
    writes.extend(
        (
            "INSERT INTO canon.mrt_resolved_templates (id,basis,template) VALUES (?,?,?::JSON)",
            [row["id"], basis, json.dumps(row, ensure_ascii=False)],
        )
        for row in templates
    )
    transaction = f"{invocation}/model"
    reply = store.writer_adapter.write_sql(
        store.writer,
        transaction,
        transaction,
        statements=writes,
        batch_context=store.publish,
    )
    return ModelCommit(
        basis,
        basis,
        transaction,
        store.writer,
        store.writer_adapter._server_instance,
        reply["outcome"]["commit_id"],
    )
