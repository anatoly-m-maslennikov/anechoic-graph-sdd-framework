"""Extract the historical startup roster and C217 hash view for regression checks."""

import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "policy-library"))
from studio_atoms import atoms

STAGE_ONE_OWNERS = {
    "anechoic_loader": ("anechoicLoader", {211}),
    "atom_processor": ("atomProcessor", {217}),
    "canon": ("canon", {204, 213, 214, 215}),
}


# Fixed historical roster: the newly Active per-builder records are tested
# independently until the builder endpoints select them together.
PER_BUILDER_RECORD_ATOMS = {f"AN-S-{number}" for number in range(5905, 5914)}


def definitions(project: Path, *, projection: bool = False) -> list[tuple[str, str, bool, str]]:
    rows = {}
    selected = [path for path in atoms(project) if path.name.split("-SWE-", 1)[0] not in PER_BUILDER_RECORD_ATOMS]
    for template in ("TABLE", "VIEW"):
        for path in (path for path in selected if path.match(f"*-{template}_DDL--*.md")):
            prefix, sep, body = path.read_text(encoding="utf-8").partition("\n## Formal DDL\n")
            component = re.search(r"^container:\n  component: C(\d+)$", prefix, re.MULTILINE)
            if not component:
                raise ValueError(f"{path}: missing Component owner")
            component_id = int(component[1])
            allowed_owner = any(component_id in owners for _, owners in STAGE_ONE_OWNERS.values())
            if not allowed_owner:
                continue
            block = re.fullmatch(r"\s*```sql\n(.*?)\n```\s*", body, re.DOTALL)
            if not sep or not block or f"  template: {template.lower()}_ddl\n" not in prefix:
                raise ValueError(f"{path}: expected one {template} DDL block")
            statement = block[1]
            target = re.match(rf"CREATE {template}(?: IF NOT EXISTS)? ([a-z_]+)\.([a-z_]+)[\s(]", statement)
            if not target or target[1] not in STAGE_ONE_OWNERS:
                raise ValueError(f"{path}: expected named Stage 1 object")
            schema, name = target.groups()
            identity = re.search(
                r'\n## Formal Identity\n\s*```lean\nimport C213\n\s*'
                r'def schemaIdentity : Anechoic\.Model\.SchemaIdentity := '
                r'⟨"C(\d+)", "([a-z_]+\.[a-z_]+)"⟩\n```\s*$',
                prefix,
            )
            if not identity or identity.groups() != (str(component_id), f"{schema}.{name}"):
                raise ValueError(f"{path}: Schema Identity must match its owner and DDL object")
            owner, owners = STAGE_ONE_OWNERS[schema]
            if component_id not in owners or f"{schema}.{name}" in rows:
                raise ValueError(f"{path}: foreign owner or duplicate object")
            is_projection = (schema, name) == ("atom_processor", "mrt_current_hashes")
            if is_projection and (component_id != 217 or template != "VIEW"):
                raise ValueError(f"{path}: expected the C217 view")
            if projection == is_projection:
                rows[f"{schema}.{name}"] = (owner, name, template == "VIEW", statement)
    return [rows[name] for name in sorted(rows)]


def reflected_sql(rows: list[tuple[str, str, bool, str]]) -> dict[tuple[str, str], str]:
    import duckdb

    with duckdb.connect(":memory:") as db:
        for schema in STAGE_ONE_OWNERS:
            db.execute(f"CREATE SCHEMA {schema}")
        # The DDL graph has one foreign key, ordered by its owner names.
        # Create every table before resolving view dependencies.
        for _, _, _, statement in sorted(rows, key=lambda row: (row[2], row[0], row[1])):
            parsed = db.extract_statements(statement)
            if len(parsed) != 1 or parsed[0].type != duckdb.StatementType.CREATE:
                raise ValueError("Expected one owner CREATE statement")
            db.execute(statement)
        found = db.execute("""
            SELECT schema_name, table_name, sql FROM duckdb_tables()
            WHERE database_name = current_database()
            UNION ALL
            SELECT schema_name, view_name, sql FROM duckdb_views()
            WHERE database_name = current_database()
        """).fetchall()
    schema_by_owner = {owner: schema for schema, (owner, _) in STAGE_ONE_OWNERS.items()}
    return {
        (owner, name): definition
        for schema, observed_name, definition in found
        for owner, name, _, _ in rows
        if schema == schema_by_owner[owner] and observed_name == name
    }


def lean_literal(value: object) -> str:
    return json.dumps(value, ensure_ascii=False)


def lean_fixture(rows: list[tuple[str, str, bool, str]], reflection: dict[tuple[str, str], str]) -> str:
    reflected = [(owner, name, view, statement, reflection[owner, name])
                 for owner, name, view, statement in rows]
    basis = hashlib.sha256(lean_literal(reflected).encode()).hexdigest()
    items = ",\n  ".join(
        f"⟨⟨.{owner}, {lean_literal(name)}, {str(view).lower()}⟩, "
        f"{lean_literal(statement)}, {lean_literal(definition)}⟩"
        for owner, name, view, statement, definition in reflected
    )
    return f"""open Anechoic.SchemaInstallation (ObjectDefinition)
open Anechoic.Programmatic.Endpoint (acceptsStageOneSchema stageOneStartupCatalog)

private def owner_ddl : List ObjectDefinition := [
  {items}]

#guard acceptsStageOneSchema (owner_ddl.map (·.object))

private def fixture_catalog : InstalledCatalog :=
  ⟨"stage-one", "{basis}", stageOneStartupCatalog.filterMap fun object =>
    owner_ddl.find? (·.object == object)⟩
"""


if __name__ == "__main__":
    project = Path(sys.argv[1])
    if sys.argv[2:] == ["--hash-view"]:
        ((_, _, _, statement),) = definitions(project, projection=True)
        print("namespace Anechoic.AtomPublication")
        print(f"def current_formal_hash_view : String := {lean_literal(statement)}")
        print("end Anechoic.AtomPublication")
        raise SystemExit(0)
    rows = definitions(project)
    if sys.argv[2:] == ["--duckdb"]:
        reflection = reflected_sql(rows)
    elif not sys.argv[2:]:
        reflection = {(owner, name): statement for owner, name, _, statement in rows}
    else:
        raise SystemExit("usage: stage_one_ddl.py PROJECT [--duckdb | --hash-view]")
    sys.stdout.write(lean_fixture(rows, reflection))
