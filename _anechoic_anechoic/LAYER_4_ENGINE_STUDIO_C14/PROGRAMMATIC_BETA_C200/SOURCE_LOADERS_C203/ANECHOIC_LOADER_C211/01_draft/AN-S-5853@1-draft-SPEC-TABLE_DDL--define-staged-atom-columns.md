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

Store one row version for each changed parsed carrier. The four
carrier fields are filename, filepath, header, and content. The
version covers generation numbers from valid_from up to valid_until,
which is exclusive. Use NULL for the open interval. Closing an interval
on deletion or parse failure preserves the earlier versions.

C211 is the only writer. Within a generation, it resolves the ordered
batch to one final outcome per path. A foreground capture starts with
its admitted file set. An incremental capture changes only its
admitted paths. An unchanged carrier keeps its existing interval.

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
