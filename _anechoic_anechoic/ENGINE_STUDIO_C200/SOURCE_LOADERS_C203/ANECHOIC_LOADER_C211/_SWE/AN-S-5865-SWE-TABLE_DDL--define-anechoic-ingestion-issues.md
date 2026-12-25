---
atom_family: SPEC
atom_id: AN-S-5865
container:
  component: C211
tier: 2
context:
  template: table_ddl
  viewpoint: SWE
state:
  status: active
  version: 1
---

## Summary

Define ANECHOIC ingestion issues

## Purpose

Record a carrier format failure with its load attempt ID, source filename and
filepath, diagnostic code, and message.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C211", "anechoic_loader.stg_ops_ingestion_issues_atoms"⟩
```

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS anechoic_loader.stg_ops_ingestion_issues_atoms (
    attempt_id VARCHAR NOT NULL,
    filename VARCHAR NOT NULL,
    filepath VARCHAR NOT NULL,
    code VARCHAR NOT NULL,
    message VARCHAR NOT NULL
);
```
