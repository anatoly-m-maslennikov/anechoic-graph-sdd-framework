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

Publish the Project Identity and its Structure input basis.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C214", "canon.mrt_project"⟩
```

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
