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

Store each attempt. On a successful staging transaction, atomically
bind the attempt to its unique generation and the next database-local
generation number. Keep the binding after release. The retained flag
indicates that C217 can still query the generation.

Attempt and generation identities are unique within the Project
database, including across Runtime restarts. Continuous and archive
loads name the latest committed predecessor. A new foreground capture
has no predecessor in its watcher session and still receives the next
database-local generation number.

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
