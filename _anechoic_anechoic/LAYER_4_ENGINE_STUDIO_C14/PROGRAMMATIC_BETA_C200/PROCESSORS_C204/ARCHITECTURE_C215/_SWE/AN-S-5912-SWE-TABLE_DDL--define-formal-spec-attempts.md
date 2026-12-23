---
atom_family: SPEC
atom_id: AN-S-5912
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

Define formal spec attempts columns

## Purpose

Only C215 may create or alter this table or write its rows. Keep one row per Runtime instance and attempt, recording the exact input basis and known or unknown settlement.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C215", "canon.ops_formal_spec_attempts"⟩
```

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS canon.ops_formal_spec_attempts (
    instance_id VARCHAR NOT NULL,
    attempt_id VARCHAR NOT NULL,
    processor VARCHAR NOT NULL CHECK (processor = 'architecture'),
    input_basis JSON NOT NULL,
    status VARCHAR NOT NULL CHECK (status IN ('pending', 'committed', 'failed', 'unknown')),
    started_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (instance_id, attempt_id)
);
```
