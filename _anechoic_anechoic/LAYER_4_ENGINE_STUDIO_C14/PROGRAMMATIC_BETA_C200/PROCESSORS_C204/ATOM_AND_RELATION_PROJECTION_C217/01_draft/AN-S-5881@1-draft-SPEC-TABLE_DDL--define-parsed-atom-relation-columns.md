---
atom_family: SPEC
atom_id: AN-S-5881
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

Define parsed Atom Relation columns

## Purpose

Record each authored outgoing Relation name and target reference. Use
`source` and `source_version` to join the edge to the parsed Atom's
`id` and `version`.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C217", "atom_processor.int_parsed_atom_relations"⟩
```

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS atom_processor.int_parsed_atom_relations (
    source VARCHAR NOT NULL,
    source_version UBIGINT NOT NULL CHECK (source_version > 0),
    relation VARCHAR NOT NULL,
    target VARCHAR NOT NULL,
    PRIMARY KEY (source, source_version, relation, target)
);
```
