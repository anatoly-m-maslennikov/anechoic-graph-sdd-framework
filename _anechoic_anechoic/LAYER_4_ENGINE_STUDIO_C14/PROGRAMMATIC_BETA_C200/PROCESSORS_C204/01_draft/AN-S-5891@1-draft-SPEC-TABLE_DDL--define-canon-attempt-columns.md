---
atom_family: SPEC
atom_id: AN-S-5891
container:
  component: C204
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

Define Canon attempt columns

## Purpose

Keep one attempt under its existing Runtime instance and attempt ID. The builder records the input basis at start and updates that row at settlement.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C204", "canon.ops_canon_attempts"⟩
```

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS canon.ops_canon_attempts (
    instance_id VARCHAR NOT NULL,
    attempt_id VARCHAR NOT NULL,
    processor VARCHAR NOT NULL CHECK (processor IN ('model', 'structure', 'architecture')),
    input_basis JSON NOT NULL,
    status VARCHAR NOT NULL CHECK (status IN ('pending', 'committed', 'failed', 'unknown')),
    started_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (instance_id, attempt_id)
);
```
