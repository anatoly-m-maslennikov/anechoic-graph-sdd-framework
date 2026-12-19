---
atom_family: SPEC
atom_id: AN-S-5854
container:
  component: C221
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

Define SQL Bookmarks

## Purpose

Store named SQL queries independently of a Console session.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C221", "iwe.bookmarks"⟩
```

## Formal DDL

```sql
CREATE TABLE iwe.bookmarks (
    name VARCHAR,
    sql VARCHAR
);
```
