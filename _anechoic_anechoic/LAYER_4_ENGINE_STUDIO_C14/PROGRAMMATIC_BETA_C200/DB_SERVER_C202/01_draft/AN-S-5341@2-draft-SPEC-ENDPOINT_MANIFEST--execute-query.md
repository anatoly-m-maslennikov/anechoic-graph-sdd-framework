---
atom_family: SPEC
atom_id: AN-S-5341
container:
  component: C202
tier: 2
context:
  template: endpoint_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

execute_query

## Purpose

Execute one RO statement or an ordered RW transaction on a live connection.
Keep the shared RW connection with its active batch through settlement.
Classify invalid SQL as caller input when DuckDB identifies the input
error and confirms no effects committed.

## Identity

```lean
import C202

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbServer.Solution

def entryIdentity : EntryIdentity := ⟨.dbServer, "execute_query", .endpoint⟩
```

## Contract

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) (mode : FormalSpec.AccessMode) :=
  Anechoic.DbServer.execute_query binding mode
```

## Solution

```lean
namespace Anechoic.DbServer.execute_query

@[imports] def imports : FormalSpec.SolutionImports :=
  [.module "libduckdb_sys"]

end Anechoic.DbServer.execute_query

@[solution_function]
def execute_query (exchange : Exchange) (native : NativeOperations) (registry : ConnectionRegistry)
    (mode : FormalSpec.AccessMode) : (sql_signature mode).1 → DatabaseReply (sql_signature mode).2 :=
  match mode with
  | .ro => fun request => reply (read_from_open_connection exchange native registry request)
  | .rw => fun request => reply (commit_ordered_transaction exchange native registry request)
```
