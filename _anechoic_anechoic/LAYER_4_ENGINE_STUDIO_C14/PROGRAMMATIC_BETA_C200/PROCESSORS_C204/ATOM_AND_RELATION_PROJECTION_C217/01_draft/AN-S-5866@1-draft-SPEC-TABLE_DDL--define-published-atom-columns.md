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

Publish one row per validated Atom revision. The row exposes ID and version,
the file carrier's derived Name and Path, Header and Content, and projected
Relations. Role, status, Template, and Viewpoint are read from Header.
A Model can add derived columns.

## Formal DDL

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
