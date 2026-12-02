"""Project transient parser records into the two public SQL tables."""

from __future__ import annotations

import hashlib
from itertools import chain
from pathlib import PurePosixPath
from typing import Any

from .content_columns import content_columns
from ...content_schema import ContentSchema
from ...graph_store import build_graph, quote_identifier
from ...header_columns import HeaderColumn, HeaderSchema, _matches_format
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    sources.inventory.source_row__pub import (
        canonical,
    )  # fmt: skip


ATOM_METADATA_FIELDS = (
    "relative_path",
    "filename",
    "status_group",
    "reference",
)
ATOM_TRAILER_FIELDS = ("header.relations", "hash")
_CARRIER_FIELDS = ("relative_path", "filename", "reference", "hash")
SCOPE_FIELDS = (
    "name",
    "scope_unit_id",
    "parent_name",
    "declared_label",
    "ordered",
    "order_number",
    "declaration_source_path",
    "declaration_version",
    "relations",
    "hash",
)
Row = dict[str, Any]
Outgoing = dict[tuple[str, str], dict[str, list[dict[str, object]]]]


def carrier_key(path: str, filename: str) -> str:
    return hashlib.sha256(f"{path}\0{filename}".encode()).hexdigest()


def atom_fields(
    header_schema: HeaderSchema, content_schema: ContentSchema
) -> tuple[str, ...]:
    return (
        *ATOM_METADATA_FIELDS,
        *header_schema.names,
        *content_schema.names,
        *ATOM_TRAILER_FIELDS,
    )


def _header_value(row: Row, schema: HeaderSchema, column: HeaderColumn) -> Any:
    if row["status_group"] != "Archived" and not row.get("_retain_parsed"):
        return schema.value(row, column)
    try:
        value = schema.value(row, column)
    except TypeError, ValueError:
        return None
    return (
        value
        if value is None or _matches_format(value, column.format)
        else None
    )


def _atom(
    row: Row,
    outgoing: Outgoing,
    header_schema: HeaderSchema,
    content_schema: ContentSchema,
) -> Row:
    path = PurePosixPath(row["source_path"])
    reference = row.get("ref")
    relations = (
        outgoing.get(("Atom", reference), {})
        if isinstance(reference, str)
        else {}
    )
    if row.get("_graph_excluded"):
        relations = {}
        for edge in row.get("_carrier_relation_edges_json", ()):
            relations.setdefault(edge["relation_type"], []).append(
                _target(edge)
            )
    public: Row = {
        "relative_path": path.parent.as_posix(),
        "filename": path.name,
        "status_group": row["status_group"],
        "reference": reference,
        **{
            column.name: _header_value(row, header_schema, column)
            for column in header_schema.columns
        },
        **content_columns(row, content_schema),
        "header.relations": relations,
    }
    public["hash"] = hashlib.sha256(
        canonical(public).encode("utf-8")
    ).hexdigest()
    return public


def _scope(row: Row, outgoing: Outgoing) -> Row:
    public: Row = {
        field: row[field]
        for field in SCOPE_FIELDS
        if field not in {"relations", "hash"}
    }
    name = row.get("name")
    public["relations"] = (
        outgoing.get(("Scope Unit", name), {}) if isinstance(name, str) else {}
    )
    public["hash"] = hashlib.sha256(
        canonical(public).encode("utf-8")
    ).hexdigest()
    return public


def atom_key(row: Row) -> tuple[str, str]:
    path = PurePosixPath(row["source_path"])
    return path.parent.as_posix(), path.name


def _target(edge: Row) -> dict[str, object]:
    return {
        "kind": edge["target_kind"],
        "reference": edge["target_ref"],
        "derived": edge["derived"],
    }


def _outgoing(atoms: list[Row], scopes: list[Row]) -> Outgoing:
    outgoing: Outgoing = {}
    for row in chain(atoms, scopes):
        for edge in row["relation_edges_json"]:
            source = (str(edge["source_kind"]), str(edge["source_ref"]))
            relation_type = str(edge["relation_type"])
            outgoing.setdefault(source, {}).setdefault(
                relation_type, []
            ).append(_target(edge))
    for relations in outgoing.values():
        for targets in relations.values():
            targets.sort(
                key=lambda target: (
                    target["kind"],
                    target["reference"],
                    target["derived"],
                )
            )
    return outgoing


def projected_rows(
    atoms: list[Row],
    scopes: list[Row],
    header_schema: HeaderSchema,
    content_schema: ContentSchema,
    *,
    previous_atoms: dict[tuple[str, str], tuple[Row, Row]] | None = None,
) -> tuple[list[Row], list[Row]]:
    """Return public rows from the already-materialized source graph."""
    outgoing = _outgoing(atoms, scopes)
    public_atoms = []
    for row in atoms:
        cached = (previous_atoms or {}).get(atom_key(row))
        public_atoms.append(
            cached[1]
            if cached is not None and cached[0] is row
            else _atom(row, outgoing, header_schema, content_schema)
        )
    return public_atoms, [_scope(row, outgoing) for row in scopes]


def _snapshot_atom(row: Row) -> Row:
    if row["status_group"] != "Archived":
        return row
    return {
        key: row[key]
        for key in (
            "relative_path",
            "filename",
            "status_group",
            "reference",
            "hash",
        )
    }


def insert_public_rows(
    connection: Any,
    name: str,
    fields: tuple[str, ...],
    rows: list[Row],
    *,
    json_fields: frozenset[str],
) -> None:
    """Keep small edits row-oriented; bind larger batches column-wise."""
    if rows:
        placeholders = ",".join("?" for _ in fields)
        if len(rows) <= 8:
            connection.executemany(
                f"INSERT INTO {name} VALUES ({placeholders})",
                [
                    tuple(
                        canonical(row[field])
                        if field in json_fields and row[field] is not None
                        else row[field]
                        for field in fields
                    )
                    for row in rows
                ],
            )
            return
        operands = ",".join("unnest(?)" for _ in fields)
        statement = f"INSERT INTO {name} SELECT {operands}"
        for offset in range(0, len(rows), 1000):
            batch = rows[offset : offset + 1000]
            columns = [
                [
                    canonical(row[field])
                    if field in json_fields and row[field] is not None
                    else row[field]
                    for row in batch
                ]
                for field in fields
            ]
            connection.execute(statement, columns)


def insert_atom_rows(connection, fields, rows, *, json_fields):
    keyed = [
        {
            "carrier_key": carrier_key(row["relative_path"], row["filename"]),
            **row,
        }
        for row in rows
    ]
    insert_public_rows(
        connection,
        "int.atom_projection_carriers",
        ("carrier_key", *_CARRIER_FIELDS),
        keyed,
        json_fields=frozenset(),
    )
    insert_public_rows(
        connection,
        "mrt.atoms",
        (
            "carrier_key",
            *(field for field in fields if field not in _CARRIER_FIELDS),
        ),
        keyed,
        json_fields=json_fields,
    )


def _create_public_tables(
    connection, header_schema, content_schema, create_atom_tables
):
    columns = [
        "status_group VARCHAR NOT NULL",
        *(
            f"{quote_identifier(column.name)} {column.format}"
            for column in header_schema.columns
        ),
        *(
            f"{quote_identifier(name)} VARCHAR"
            for name in content_schema.names
        ),
        '"header.relations" JSON NOT NULL',
    ]
    create_atom_tables(
        connection, atom_fields(header_schema, content_schema), columns
    )
    connection.execute(
        "CREATE TABLE main.scope_units(\n"
        "        name VARCHAR PRIMARY KEY, scope_unit_id VARCHAR UNIQUE, "
        "parent_name VARCHAR,\n"
        "        declared_label VARCHAR, ordered BOOLEAN NOT NULL, "
        "order_number BIGINT,\n"
        "        declaration_source_path VARCHAR NOT NULL UNIQUE, "
        "declaration_version BIGINT NOT NULL,\n"
        "        relations JSON NOT NULL, hash VARCHAR NOT NULL\n"
        "    )"
    )


def insert_rows(
    connection: Any,
    atoms: list[Row],
    scopes: list[Row],
    *,
    create_atom_tables,
    header_schema: HeaderSchema,
    content_schema: ContentSchema,
    relation_types: set[str] | None = None,
) -> tuple[list[Row], list[Row]]:
    """Create public tables and return the inserted rows."""
    build_graph(connection, atoms, scopes, relation_types)
    fields = atom_fields(header_schema, content_schema)
    outgoing = _outgoing(atoms, scopes)
    scope_rows = [_scope(row, outgoing) for row in scopes]
    _create_public_tables(
        connection, header_schema, content_schema, create_atom_tables
    )
    atom_rows = []
    for offset in range(0, len(atoms), 1000):
        batch = [
            _atom(row, outgoing, header_schema, content_schema)
            for row in atoms[offset : offset + 1000]
        ]
        insert_atom_rows(
            connection,
            fields,
            batch,
            json_fields=header_schema.json_names | {"header.relations"},
        )
        atom_rows.extend(_snapshot_atom(row) for row in batch)
    insert_public_rows(
        connection,
        "main.scope_units",
        SCOPE_FIELDS,
        scope_rows,
        json_fields=frozenset({"relations"}),
    )
    return atom_rows, scope_rows
