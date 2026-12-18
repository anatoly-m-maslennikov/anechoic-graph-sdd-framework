---
atom_family: SPEC
atom_id: AN-S-5886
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

Define published Project columns

## Purpose

Store the compiled Project Identity and Structure basis. Record the Model
and Component Identity bases used by C214 in the same row. The database
permits at most one Project row.

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS canon.mrt_project (
    singleton BOOLEAN PRIMARY KEY DEFAULT TRUE CHECK (singleton),
    basis VARCHAR NOT NULL,
    model_basis VARCHAR NOT NULL,
    identity_basis VARCHAR NOT NULL,
    identity JSON NOT NULL
);
```
