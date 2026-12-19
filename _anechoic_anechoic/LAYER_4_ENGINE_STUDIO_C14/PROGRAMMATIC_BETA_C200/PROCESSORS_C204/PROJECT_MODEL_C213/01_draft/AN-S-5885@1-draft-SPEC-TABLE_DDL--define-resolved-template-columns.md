---
atom_family: SPEC
atom_id: AN-S-5885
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

Define resolved Template columns

## Purpose

Store each resolved Template and the Model publication basis that produced it.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C213", "canon.mrt_resolved_templates"⟩
```

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS canon.mrt_resolved_templates (
    id VARCHAR PRIMARY KEY,
    basis VARCHAR NOT NULL,
    template JSON NOT NULL
);
```
