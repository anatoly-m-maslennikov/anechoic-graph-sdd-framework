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

C217 prepares the typed publication rows in SQL from the retained
STG generation and its INT joins. Bind the Model and Template metadata,
the staging basis, and the dirty paths. The transaction creates
c217_rows as a temporary table with a path key and a typed Atom struct.
It creates c217_attempts as a temporary table with a path key,
revision key, and optional rejection. INSERT BY NAME publishes valid
rows. Match returned carrier paths and record the rejected candidates.
Drop the temporary tables before commit. Missing optional values remain NULL. The SQL and Lean
checks must agree on acceptance, diagnostics, and scalar and list
values, including arbitrary-size integers.

C217 compares the installed DuckDB definition with the generated one.
Install the table when absent and replace it when the Model changes
the definition. Otherwise keep the table and apply row differences.
Include dependents of old and new keys and Relations.

Submit STG reads, INT preparation, MRT writes, issues, and any required
DDL through one DB Adapter transaction. Publish a receipt after that
transaction commits. The ordered transaction starts with Model and
staging guards. A required predicate, formula, or Relation without a
verified lowering fails preparation of the SQL plan for that basis.
