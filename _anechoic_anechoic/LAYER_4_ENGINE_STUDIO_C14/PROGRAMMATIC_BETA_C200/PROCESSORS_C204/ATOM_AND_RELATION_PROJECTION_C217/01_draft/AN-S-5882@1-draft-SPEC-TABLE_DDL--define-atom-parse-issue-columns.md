---
atom_family: SPEC
atom_id: AN-S-5882
container:
  component: C217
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

Define Atom parse issue columns

## Purpose

Record a Model or parse diagnostic against its file carrier. Include the ID and version when they can be decoded.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C217", "atom_processor.ops_parse_atom_issues"⟩
```

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS atom_processor.ops_parse_atom_issues (
    path VARCHAR NOT NULL,
    id VARCHAR,
    version UBIGINT CHECK (version > 0),
    code VARCHAR NOT NULL,
    message VARCHAR NOT NULL
);
```
