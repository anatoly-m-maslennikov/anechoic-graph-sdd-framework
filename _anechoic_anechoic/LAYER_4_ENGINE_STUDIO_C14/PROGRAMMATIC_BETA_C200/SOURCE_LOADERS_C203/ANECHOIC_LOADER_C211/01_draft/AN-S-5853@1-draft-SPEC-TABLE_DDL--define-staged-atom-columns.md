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

Store the four fields the ANECHOIC Loader extracts from each parsed carrier.

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS anechoic_loader.stg_atoms (
    filename VARCHAR,
    filepath VARCHAR,
    header JSON,
    content JSON
);
```
