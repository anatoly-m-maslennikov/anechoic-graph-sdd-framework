---
atom_family: SPEC
atom_id: AN-S-5911
container:
  component: C215
tier: 2
context:
  template: table_ddl
  viewpoint: SWE
state:
  status: active
  version: 1
  updated_at: '2026-12-23T05:29:43Z'
---
## Summary

Define formal spec applied columns

## Purpose

Only C215 may create or alter this table or write its rows. Its applied hashes settle in the same transaction as the builder's published output. Runtime reads this table but cannot modify it.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C215", "canon.ops_formal_spec_applied"⟩
```

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS canon.ops_formal_spec_applied (
    id VARCHAR NOT NULL,
    version UBIGINT NOT NULL CHECK (version > 0),
    section VARCHAR NOT NULL CHECK (section IN ('identity', 'access', 'contract', 'solution', 'formal_endpoints', 'formal_claim')),
    hash VARCHAR NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id, section)
);
```
