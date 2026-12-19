---
atom_family: SPEC
atom_id: AN-S-5853
container:
  component: C211
tier: 2
context:
  template: table_ddl
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-14T18:11:37.272588+00:00'
---
## Summary

Define staged Atom columns

## Purpose

Store filepath, filename, header, and content per parsed carrier version.
Each version is visible from valid_from until the exclusive valid_until.
C211 owns these rows.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C211", "anechoic_loader.stg_atoms"⟩
```

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS anechoic_loader.stg_atoms (
    filepath VARCHAR NOT NULL,
    valid_from UBIGINT NOT NULL CHECK (valid_from > 0),
    valid_until UBIGINT CHECK (valid_until > valid_from),
    filename VARCHAR NOT NULL,
    header JSON NOT NULL,
    content JSON NOT NULL,
    PRIMARY KEY (filepath, valid_from)
);
```
