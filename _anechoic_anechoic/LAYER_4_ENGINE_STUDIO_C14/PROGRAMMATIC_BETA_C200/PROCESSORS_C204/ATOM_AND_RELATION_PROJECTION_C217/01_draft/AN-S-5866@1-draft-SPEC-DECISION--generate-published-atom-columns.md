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

C217 gives the resulting ordered statements and values to the DB Adapter.
The table definition, its rows, and the Current formal hash view commit
in the same transaction. Verify the schema and published rows for the
canonical Model and a Template extension before binding the production
path.
