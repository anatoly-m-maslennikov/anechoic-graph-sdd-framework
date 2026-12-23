---
atom_family: SPEC
atom_id: AN-S-5913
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

Define formal spec compile issues columns

## Purpose

Only C215 may create or alter this table or write its rows. Record one issue per ordinal of an attempt in that same owner's attempt table.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C215", "canon.ops_formal_spec_compile_issues"⟩
```

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS canon.ops_formal_spec_compile_issues (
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
        REFERENCES canon.ops_formal_spec_attempts (instance_id, attempt_id)
);
```
