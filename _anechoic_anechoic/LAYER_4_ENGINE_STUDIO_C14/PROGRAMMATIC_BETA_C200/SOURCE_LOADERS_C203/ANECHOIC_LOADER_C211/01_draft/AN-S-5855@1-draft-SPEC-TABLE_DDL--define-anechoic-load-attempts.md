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

Store one row per load attempt. Insert it as started. Update it after the
load has a confirmed done or failed outcome.

## Formal DDL

```sql
CREATE TABLE IF NOT EXISTS anechoic_loader.stg_ops_load_attempts (
    attempt_id VARCHAR PRIMARY KEY,
    status VARCHAR NOT NULL CHECK (status IN ('started', 'done', 'failed'))
);
```
