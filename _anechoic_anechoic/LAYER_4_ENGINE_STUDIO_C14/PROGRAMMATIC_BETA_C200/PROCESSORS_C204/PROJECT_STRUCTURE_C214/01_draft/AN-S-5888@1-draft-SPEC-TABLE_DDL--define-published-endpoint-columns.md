---
atom_family: SPEC
atom_id: AN-S-5888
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

Define published Endpoint columns

## Purpose

Store each compiled Endpoint Identity under its Endpoint ID and Structure basis.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C214", "canon.mrt_endpoints"⟩
```

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS canon.mrt_endpoints (
    id VARCHAR PRIMARY KEY,
    basis VARCHAR NOT NULL,
    identity JSON NOT NULL
);
```
