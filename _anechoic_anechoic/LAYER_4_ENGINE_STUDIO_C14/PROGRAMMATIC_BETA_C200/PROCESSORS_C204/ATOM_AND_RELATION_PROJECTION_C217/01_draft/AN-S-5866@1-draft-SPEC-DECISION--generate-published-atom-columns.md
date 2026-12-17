---
atom_family: SPEC
atom_id: AN-S-5866
container:
  component: C217
tier: 2
context:
  template: DECISION
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-17T10:49:29.514370+00:00'
---
## Summary

Define published Atom columns

## Purpose

Publish one row per validated Atom revision. Generate its columns from
the effective compiled Model and resolved Templates. Use canonical
Property paths as quoted SQL column names.

Use `Header.Identity.ID` and `Header.Revision.version` as the revision
key. Flatten each declared Relation under `Header.Relations`, including
derived counterparts. The Model determines scalar and list shapes.
Use the resolved Template section names under `Content`.

C217 publishes the generated table and its Current formal hash view
under one Model basis. C204's startup installer owns the fixed part of
the Stage 1 catalog. Coordinate the cutover with failure handling and
the three Canon readers.

## Claim

The [Lean generator](../../../_SPEC/FORMAL_LEAN/programmatic-beta-endpoints/PublishedAtomSchema.lean)
defines the column list and generates the Table DDL. C217 flattens
validated values under the canonical column names at any depth the
compiled Model admits.

C217 binds the flat rows and the Model-derived JSON types to one fixed
DuckDB INSERT BY NAME statement with `json_transform_strict`. Missing
optional values bind as `NULL`. Decode BIGNUM fields as text and cast
them at assignment to the typed table.

C217 compares the installed table's canonical DuckDB definition with the
generated one. The definition includes column names, SQL types, revision
key, and constraints. A new Model hash alone does not require new DDL.

Use C211's committed change list to update affected paths and dependent
relations in place. If the Model changes and the definition stays the
same, validate the retained staging snapshot and apply row differences.
Install or replace the table and the Current formal hash view only
when the table is absent or its definition changes.

C217 submits deletes, the batch insert, and any required DDL through one
DB Adapter transaction. Verify row and graph parity with a fresh
projection, stable table identity for incremental changes, and atomic
replacement for a changed definition before binding the production path.
