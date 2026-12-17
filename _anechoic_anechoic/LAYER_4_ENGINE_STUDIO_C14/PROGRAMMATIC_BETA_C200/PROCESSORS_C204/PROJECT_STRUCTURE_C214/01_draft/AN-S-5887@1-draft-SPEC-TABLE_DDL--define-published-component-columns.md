---
atom_family: SPEC
atom_id: AN-S-5887
container:
  component: C214
tier: 2
context:
  template: table_ddl
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-17T10:56:22.704816+00:00'
---
## Summary

Define published Component columns

## Purpose

Store each compiled Component Identity under its Component ID and Structure basis.

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS canon.mrt_components (
    id VARCHAR PRIMARY KEY,
    basis VARCHAR NOT NULL,
    identity JSON NOT NULL
);
```
