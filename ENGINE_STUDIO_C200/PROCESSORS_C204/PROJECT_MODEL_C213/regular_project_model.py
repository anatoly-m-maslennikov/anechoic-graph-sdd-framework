"""C213 Project Config build and native publication on the exact admitted basis."""

import json
import subprocess
from collections.abc import Mapping
from hashlib import sha256
from pathlib import Path

from ..ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
    ProjectionBinding,
    ProjectionCommit,
)
from .lean_engine.model_build_receipt import require_model_build
from .lean_engine.project_declarations import (
    AdmittedProjectDeclaration,
    SourceRevision,
    compile_project_declarations,
)
from .lean_engine.project_model_package import ProjectModelPackage
from .project_config_inputs import read_project_config
from .regular_model import ModelCommit, ModelStore, decode_model


def publish_project_model(
    store: ModelStore,
    binding: ProjectionBinding,
    publication: ProjectionCommit,
    invocation: str,
    lean: Path,
    canonical_model: Path,
    canonical_package: Path,
    modules: Mapping[SourceRevision, str],
    destination: Path,
) -> tuple[ModelCommit, ProjectModelPackage]:
    """Compile the Runtime-admitted source/module roster and dispatch one owner write.

    Modules are the internal Project admission's names for exact revisions;
    caller input or a filesystem search cannot supply extra declarations.
    """
    inputs = read_project_config(store, binding, publication, invocation)
    if not inputs.declarations or {
        row.source for row in inputs.declarations
    } != set(modules):
        raise ValueError(
            "Project Model module roster does not match the published Project Config"
        )
    declarations = tuple(
        AdmittedProjectDeclaration(
            row.source,
            modules[row.source],
            row.template_id,
            row.viewpoint,
            row.body,
        )
        for row in inputs.declarations
    )
    package = compile_project_declarations(
        lean, canonical_model, canonical_package, declarations, destination
    )
    version = subprocess.check_output([lean, "--version"], text=True).strip()
    pin = require_model_build(package.model, package.package, version)
    raw = package.model.read_bytes()
    if (
        sha256(raw).hexdigest() != package.basis
        or pin["model_json_sha256"] != package.basis
    ):
        raise ValueError(
            "Effective package does not match the checked C213 output"
        )
    model, templates = decode_model(raw)
    writes = [
        inputs.guard(),
        ("DELETE FROM canon.mrt_resolved_templates", []),
        ("DELETE FROM canon.mrt_model", []),
        ("DELETE FROM canon.ops_model_applied", []),
        (
            "INSERT INTO canon.mrt_model (basis,model) VALUES (?,?::JSON)",
            [package.basis, model],
        ),
    ]
    writes.extend(
        (
            "INSERT INTO canon.mrt_resolved_templates (id,basis,template) VALUES (?,?,?::JSON)",
            [row["id"], package.basis, json.dumps(row, ensure_ascii=False)],
        )
        for row in templates
    )
    for row in inputs.declarations:
        atom_id, version = row.source.atom_ref.rsplit("@", 1)
        writes.append(
            (
                "INSERT INTO canon.ops_model_applied (id,version,section,hash) VALUES (?,?,'formal_claim',sha256(?))",
                [atom_id, int(version), row.formal_declaration],
            )
        )
    transaction = f"{invocation}/model"
    outcome = store.writer_adapter.write_sql(
        store.writer,
        transaction,
        transaction,
        statements=writes,
        batch_context=store.publish,
    )["outcome"]
    commit = ModelCommit(
        package.basis,
        inputs.basis,
        transaction,
        store.writer,
        store.writer_adapter._server_instance,
        outcome["commit_id"],
        pin["build_receipt_sha256"],
    )
    return commit, package
