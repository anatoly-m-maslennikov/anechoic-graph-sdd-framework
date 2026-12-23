"""Apply a verified image catalog under the table owner's issued C209 grant."""

from dataclasses import dataclass
from hashlib import sha256
import json
import re

from ..DB_ADAPTER_C209 import BatchAdmissionContext, C209Adapter, Connection

OWNED_TABLES = {
    "C211": frozenset(("anechoic_loader.stg_atoms", "anechoic_loader.stg_ops_ingestion_issues_atoms",
                       "anechoic_loader.stg_ops_load_attempts")),
    "C217": frozenset(("atom_processor.int_parsed_atoms", "atom_processor.int_parsed_atom_relations",
                       "atom_processor.ops_parse_atom_issues")),
    "C213": frozenset(("canon.mrt_model", "canon.mrt_resolved_templates")),
}
CANON_OUTPUTS = {
    "C213": OWNED_TABLES["C213"],
    "C214": frozenset(("canon.mrt_project", "canon.mrt_components", "canon.mrt_endpoints")),
    "C215": frozenset(("canon.mrt_formal_spec",)),
}
CANON_LABELS = {"C213": "model", "C214": "structure", "C215": "formal_spec"}
CANON_TABLES = {
    owner: outputs | {f"canon.ops_{CANON_LABELS[owner]}_{kind}" for kind in ("applied", "attempts", "compile_issues")}
    for owner, outputs in CANON_OUTPUTS.items()
}
CREATE = re.compile(r"^CREATE TABLE IF NOT EXISTS ([a-z_]+\.[a-z_]+)\s*\(")
VERIFY = ("SELECT CASE WHEN count(*) = 1 AND coalesce(bool_and(sql = ?),false) "
          "THEN true ELSE error('Owner table definition differs') END FROM duckdb_tables() "
          "WHERE database_name = current_database() AND schema_name || '.' || table_name = ?;")


@dataclass(frozen=True)
class Declaration:
    atom_revision: str
    owner: str
    name: str
    sql: str
    reflection: str


@dataclass(frozen=True)
class OwnerCatalog:
    owner: str
    declarations: tuple[Declaration, ...]
    regular_canon: bool = False

    @property
    def tables(self):
        return tuple(row.name for row in self.declarations)

    @property
    def basis(self):
        payload = [self.owner, [vars(row) for row in self.declarations]]
        return sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

    def verify(self, expected_basis):
        required = (CANON_TABLES if self.regular_canon else OWNED_TABLES).get(self.owner)
        if (not isinstance(expected_basis, str) or self.basis != expected_basis or required is None
                or len(set(self.tables)) != len(self.tables) or set(self.tables) != required):
            raise ValueError("Missing, duplicate, foreign, or unpinned owner catalog")
        for row in self.declarations:
            target = CREATE.match(row.sql)
            if (row.owner != self.owner or not row.atom_revision or not row.reflection
                    or target is None or target[1] != row.name):
                raise ValueError("DDL declaration does not match the owner and object")

    def statements(self):
        schemas = sorted({name.split(".", 1)[0] for name in self.tables})
        return ([(f"CREATE SCHEMA IF NOT EXISTS {schema};", []) for schema in schemas]
                + [(row.sql, []) for row in self.declarations]
                + [(VERIFY, [row.reflection, row.name]) for row in self.declarations])


@dataclass(frozen=True)
class OwnerSetup:
    adapter: C209Adapter
    writer: Connection
    grant: BatchAdmissionContext
    catalog: OwnerCatalog
    expected_basis: str

    def verify(self):
        self.catalog.verify(self.expected_basis)
        self.adapter._check_handle(self.writer, "RW")
        self.adapter._execute_batch_context(self.grant)
        if (type(self.grant) is not BatchAdmissionContext or self.grant.operation != "prepare_schema"
                or self.grant.original_component != self.catalog.owner
                or self.writer.original_component != self.catalog.owner):
            raise ValueError("Schema setup requires the DDL owner's separate issued batch grant")


@dataclass(frozen=True)
class OwnerSetupReceipt:
    owner: str
    basis: str
    tables: tuple[str, ...]
    writer: Connection
    transaction_id: str
    commit_id: str


def prepare_owned_schema(setup: OwnerSetup, invocation: str) -> OwnerSetupReceipt:
    """Apply one owner catalog atomically; C209's unknown write is propagated."""
    setup.verify()
    transaction = f"{invocation}/schema"
    reply = setup.adapter.write_sql(setup.writer, transaction, transaction, statements=setup.catalog.statements(),
                                    batch_context=setup.grant)
    outcome = reply["outcome"]
    return OwnerSetupReceipt(setup.catalog.owner, setup.expected_basis, setup.catalog.tables, setup.writer,
                             outcome["transaction_id"], outcome["commit_id"])
