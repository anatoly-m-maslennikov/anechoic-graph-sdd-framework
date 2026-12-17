---
atom_family: SPEC
atom_id: AN-S-5880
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

Define parsed Atom columns

## Purpose

Record the validated revision and the formal sections admitted by its Template. Store the extracted Header Relations for the same revision. Each formal section value is
the exact text. DuckDB records when the row was written.

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS atom_processor.int_parsed_atoms (
    id VARCHAR NOT NULL,
    version UBIGINT NOT NULL CHECK (version > 0),
    path VARCHAR NOT NULL,
    formal_sections JSON NOT NULL CHECK (json_type(formal_sections) = 'OBJECT'),
    relations JSON NOT NULL CHECK (json_type(relations) = 'OBJECT'),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id, version)
);
```
