---
atom_family: SPEC
atom_id: AN-S-5889
container:
  component: C215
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

Define published Formal Spec columns

## Purpose

Store each checked Endpoint Spec with the Model and Structure bases used to compile it.

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS canon.mrt_formal_spec (
    endpoint_id VARCHAR PRIMARY KEY,
    model_basis VARCHAR NOT NULL,
    structure_basis VARCHAR NOT NULL,
    spec JSON NOT NULL
);
```
