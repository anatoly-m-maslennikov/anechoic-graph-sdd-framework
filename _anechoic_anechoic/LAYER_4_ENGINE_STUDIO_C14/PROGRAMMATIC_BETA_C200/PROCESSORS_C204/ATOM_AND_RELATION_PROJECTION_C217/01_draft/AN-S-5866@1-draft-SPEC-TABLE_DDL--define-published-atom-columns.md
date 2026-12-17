---
atom_family: SPEC
atom_id: AN-S-5866
container:
  component: C217
tier: 2
context:
  template: table_ddl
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

## Formal DDL

This block is the existing fixed-catalog test fixture. The generated
DDL replaces it when C217 owns schema publication. See the
[Lean generator](../../../_SPEC/FORMAL_LEAN/programmatic-beta-endpoints/PublishedAtomSchema.lean).

```sql
CREATE TABLE IF NOT EXISTS atom_processor.mrt_atoms (
    id VARCHAR NOT NULL,
    version UBIGINT NOT NULL CHECK (version > 0),
    name VARCHAR NOT NULL,
    path VARCHAR NOT NULL,
    header JSON NOT NULL,
    content JSON NOT NULL,
    relations JSON NOT NULL,
    PRIMARY KEY (id, version)
);
```
