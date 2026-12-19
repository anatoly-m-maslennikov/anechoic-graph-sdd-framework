---
atom_family: SPEC
atom_id: AN-S-5890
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

Define Canon applied hash columns

## Purpose

Store the last handled formal hash for each Atom and section. The owning builder changes its rows in the same transaction as successful publication.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C204", "canon.ops_canon_applied"⟩
```

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS canon.ops_canon_applied (
    id VARCHAR NOT NULL,
    version UBIGINT NOT NULL CHECK (version > 0),
    section VARCHAR NOT NULL CHECK (section IN ('identity', 'contract', 'solution', 'formal_endpoints', 'formal_claim')),
    hash VARCHAR NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id, section)
);
```
