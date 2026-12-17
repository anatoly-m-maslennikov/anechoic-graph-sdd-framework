---
atom_family: SPEC
atom_id: AN-S-5884
container:
  component: C213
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

Define published Model columns

## Purpose

Store a compiled Model and its publication basis. Publish the Model and resolved Templates in one database transaction.

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS canon.mrt_model (
    basis VARCHAR PRIMARY KEY,
    model JSON NOT NULL
);
```
