---
atom_family: SPEC
atom_id: AN-S-5345
container:
  component: C209
tier: 2
context:
  template: entry_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---
## Summary

write_sql

## Identity

```lean
import C209

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbAdapter.Solution

def entryIdentity : EntryIdentity := ⟨.dbAdapter, "write_sql", .endpoint⟩
```

## Purpose

Run an owned ordered write batch through the DB Adapter.

## Contract declaration

Use `table_write_failed` when the database confirms the abort for the
submitted transaction and identifies the table. A missing or invalid
terminal reply after possible dispatch yields `commit_outcome_unknown`
with the submitted transaction ID.

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) :=
  Anechoic.DbAdapter.write_sql binding
```

## Solution declaration

```lean
@[solution_function]
def write_sql (exchange : Exchange) (server : ServerCalls) (request : TransactionRequest) :
    DatabaseReply CommitReceipt :=
  write_on_server exchange server request
```
