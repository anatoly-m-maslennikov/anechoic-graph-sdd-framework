"""Read C213's Active Project Model declarations from a settled C217 basis."""

import json
from typing import TYPE_CHECKING

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

from .lean_engine.project_declarations import SourceRevision
from .regular_model import ModelStore

if TYPE_CHECKING:
    from ..ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
        ProjectionBinding,
        ProjectionCommit,
    )

READ_DECLARATIONS = """
WITH model AS (
  SELECT count(*) AS n, min(basis) AS basis, min(sha256(model::VARCHAR)) AS digest FROM canon.mrt_model
), declarations AS (
  SELECT "Header.Carrier.File.path" AS path, "Header.Revision.Ref ID" AS atom_ref,
         "Header.Directive.Template" AS template_id, "Header.Directive.Project Config.Viewpoint" AS viewpoint,
         "Content.Summary" AS summary, "Content.Meaning" AS meaning,
         "Content.Formal Declaration" AS formal_declaration
  FROM atom_processor.mrt_atoms
  WHERE "Header.Revision.status" = 'active'
    AND "Header.Directive.Project Config.Viewpoint" IS NOT NULL
)
SELECT CASE WHEN model.n = 1 AND model.basis = ? AND model.digest = model.basis
    AND NOT EXISTS (SELECT 1 FROM atom_processor.ops_parse_atom_issues)
    AND EXISTS (SELECT 1 FROM canon.mrt_resolved_templates WHERE basis = model.basis)
    AND NOT EXISTS (SELECT 1 FROM canon.mrt_resolved_templates WHERE basis <> model.basis)
    AND (SELECT sql FROM duckdb_tables() WHERE database_name = current_database()
         AND schema_name = 'atom_processor' AND table_name = 'mrt_atoms') = ?
    THEN coalesce((SELECT to_json(list(declarations ORDER BY path)) FROM declarations), '[]'::JSON)::VARCHAR
    ELSE error('C213 input does not match the settled C217 basis and layout') END AS roster,
  (SELECT sha256(to_json(list(to_json(t) ORDER BY id))::VARCHAR) FROM canon.mrt_resolved_templates t) AS templates
FROM model
"""
GUARD_DECLARATIONS = (
    "WITH captured AS ("
    + READ_DECLARATIONS
    + """)
SELECT CASE WHEN roster = ? AND templates = ? THEN true
  ELSE error('C213 Model declarations or Templates changed before publication') END
FROM captured
"""
)


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class PublishedDeclaration:
    source: SourceRevision
    template_id: str
    viewpoint: str
    summary: str
    meaning: str
    formal_declaration: str

    @property
    def body(self) -> str:
        sections = (
            ("Summary", self.summary),
            ("Meaning", self.meaning),
            ("Formal Declaration", self.formal_declaration),
        )
        return (
            "\n\n".join(
                f"## {heading}\n\n{text}" for heading, text in sections
            )
            + "\n"
        )


def _decode_declarations(encoded: str) -> tuple[PublishedDeclaration, ...]:
    try:
        rows = json.loads(encoded)
        if not isinstance(rows, list):
            raise TypeError("Expected a Project Config roster")
        result = tuple(
            PublishedDeclaration(
                SourceRevision(row["path"], row["atom_ref"]),
                row["template_id"],
                row["viewpoint"],
                row["summary"],
                row["meaning"],
                row["formal_declaration"],
            )
            for row in rows
        )
        for row in result:
            if any(
                not isinstance(value, str) or not value.strip()
                for value in (
                    row.source.path,
                    row.source.atom_ref,
                    row.template_id,
                    row.viewpoint,
                    row.summary,
                    row.meaning,
                    row.formal_declaration,
                )
            ):
                raise ValueError(
                    "Published Model Declaration has incomplete authored content"
                )
        return result
    except (TypeError, KeyError, json.JSONDecodeError) as error:
        raise ValueError("Invalid published Project Config data") from error


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class ProjectConfigInputs:
    declarations: tuple[PublishedDeclaration, ...]
    basis: str
    table_sql: str
    roster: str
    templates: str

    def guard(self) -> tuple[str, list[str]]:
        return GUARD_DECLARATIONS, [
            self.basis,
            self.table_sql,
            self.roster,
            self.templates,
        ]


def read_project_config(
    store: ModelStore,
    binding: "ProjectionBinding",
    publication: "ProjectionCommit",
    invocation: str,
) -> ProjectConfigInputs:
    """Consume a Runtime-held publication on the same server and storage, not files."""
    store.verify()
    binding.verify(publication.staged)
    scope = ("project", "runtime", "instance_id", "database", "storage_id")
    receipt, job, layout = (
        publication.database_commit,
        publication.job,
        publication.layout,
    )
    if (
        layout is None
        or publication.generation != f"{job.job_id}/atoms"
        or not receipt.commit_id.strip()
        or receipt.connection_id != binding.writer.connection_id
        or receipt.transaction_id != f"{job.job_id}/projection"
        or store.reader_adapter._server_instance
        != binding.writer_adapter._server_instance
        or store.read.target != binding.read_context.target
        or any(
            getattr(store.reader, key) != getattr(binding.writer, key)
            for key in scope
        )
    ):
        raise ValueError(
            "C213 requires the settled C217 publication on this Project"
        )
    ((encoded, templates),) = store.reader_adapter.read_sql(
        store.reader,
        f"{invocation}/project-config",
        READ_DECLARATIONS,
        [job.model_basis, layout.table_sql],
        context=store.read,
    )["data"]["rows"]
    return ProjectConfigInputs(
        _decode_declarations(encoded),
        job.model_basis,
        layout.table_sql,
        encoded,
        templates,
    )
