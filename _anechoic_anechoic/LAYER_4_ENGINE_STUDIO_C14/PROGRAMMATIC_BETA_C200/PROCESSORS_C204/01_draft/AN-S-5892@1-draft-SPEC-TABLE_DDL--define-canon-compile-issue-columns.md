---
atom_family: SPEC
atom_id: AN-S-5892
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

Define Canon compile issue columns

## Purpose

Record one warning or error per diagnostic of the exact Canon attempt.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C204", "canon.ops_canon_compile_issues"⟩
```

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS canon.ops_canon_compile_issues (
    instance_id VARCHAR NOT NULL,
    attempt_id VARCHAR NOT NULL,
    ordinal UBIGINT NOT NULL CHECK (ordinal > 0),
    severity VARCHAR NOT NULL CHECK (severity IN ('warning', 'error')),
    code VARCHAR NOT NULL,
    message VARCHAR NOT NULL,
    trace_id VARCHAR,
    path VARCHAR,
    PRIMARY KEY (instance_id, attempt_id, ordinal),
    FOREIGN KEY (instance_id, attempt_id)
        REFERENCES canon.ops_canon_attempts (instance_id, attempt_id)
);
```
