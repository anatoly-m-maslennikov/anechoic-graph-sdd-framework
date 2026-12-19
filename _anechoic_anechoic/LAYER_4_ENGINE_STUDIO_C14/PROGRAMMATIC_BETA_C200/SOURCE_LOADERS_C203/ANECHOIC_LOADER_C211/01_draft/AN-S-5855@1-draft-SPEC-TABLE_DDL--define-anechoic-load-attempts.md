---
atom_family: SPEC
atom_id: AN-S-5855
container:
  component: C211
tier: 2
context:
  template: table_ddl
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-14T18:17:27.674Z'
---
## Summary

Define ANECHOIC load attempts

## Purpose

Record load attempts and their committed generations. Keep the attempt to
generation binding after release. A retained generation remains readable
by C217.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C211", "anechoic_loader.stg_ops_load_attempts"⟩
```

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS anechoic_loader.stg_ops_load_attempts (
    attempt_id VARCHAR PRIMARY KEY,
    status VARCHAR NOT NULL CHECK (status IN ('started', 'done', 'failed')),
    generation VARCHAR UNIQUE,
    generation_no UBIGINT UNIQUE CHECK (generation_no > 0),
    retained BOOLEAN NOT NULL DEFAULT false,
    CHECK ((status = 'done') = (generation IS NOT NULL)),
    CHECK ((generation IS NULL) = (generation_no IS NULL)),
    CHECK (NOT retained OR status = 'done')
);
```
