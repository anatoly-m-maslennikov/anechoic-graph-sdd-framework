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

Execute the submitted SQL on the live connection and report its outcome.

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
    (active : List NativeWrite) (mode : FormalSpec.AccessMode) :
    (sql_signature mode).1 → Option (List NativeWrite × DatabaseReply (sql_signature mode).2) :=
  match mode with
  | .ro => fun request => some (active, reply (read_from_open_connection exchange native registry request))
  | .rw => execute_owned_write exchange native registry active
```
