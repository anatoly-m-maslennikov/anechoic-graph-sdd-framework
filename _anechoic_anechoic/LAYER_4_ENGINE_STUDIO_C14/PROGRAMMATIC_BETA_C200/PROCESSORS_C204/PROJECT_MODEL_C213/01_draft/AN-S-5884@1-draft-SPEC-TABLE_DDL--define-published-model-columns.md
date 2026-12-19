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

Store the compiled Model. Use the SHA-256 of the full applicable Model and
resolved Templates as the publication basis. Publish both in one database
transaction.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C213", "canon.mrt_model"⟩
```

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS canon.mrt_model (
    basis VARCHAR PRIMARY KEY,
    model JSON NOT NULL
);
```
