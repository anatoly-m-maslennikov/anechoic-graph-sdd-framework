---
atom_family: SPEC
atom_id: AN-S-5341
container:
  component: C202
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

execute_query

## Identity

```lean
import C202

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbServer.Solution

def entryIdentity : EntryIdentity := ⟨.dbServer, "execute_query", .endpoint⟩
```

## Purpose

Execute admitted SQL and return the database outcome.

## Contract declaration

Execute SQL only through the live connection issued by this server for
the request's database path and access mode. Refuse unknown or
mismatched handles before native execution.

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) (mode : FormalSpec.AccessMode) :=
  Anechoic.DbServer.execute_query binding mode
```

## Solution declaration

```lean
@[solution_function]
def execute_query (exchange : Exchange) (native : NativeOperations) (registry : ConnectionRegistry)
    (mode : FormalSpec.AccessMode) : (sql_signature mode).1 → DatabaseReply (sql_signature mode).2 :=
  match mode with
  | .ro => fun request => reply (read_from_open_connection exchange native registry request)
  | .rw => fun request => reply (commit_ordered_transaction exchange native registry request)
```
