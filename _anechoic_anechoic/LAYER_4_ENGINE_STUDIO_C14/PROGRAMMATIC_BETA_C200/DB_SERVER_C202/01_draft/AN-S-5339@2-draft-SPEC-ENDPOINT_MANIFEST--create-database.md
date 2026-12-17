---
atom_family: SPEC
atom_id: AN-S-5339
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

create_database

## Purpose

Provision a new database at the admitted target.

## Identity

```lean
import C202

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbServer.Solution

def entryIdentity : EntryIdentity := ⟨.dbServer, "create_database", .endpoint⟩
```

## Contract

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) :=
  Anechoic.DbServer.create_database binding
```

## Solution

```lean
/-
`create_database` creates an empty database at the requested path. Fail if that path already exists. Use the native create result before producing a receipt. Loss of a dispatched create reply leaves the outcome unknown.

If the new database is confirmed and cleanup fails, report
`create_cleanup_failed` with the creation receipt. Keep the created
database at the requested path.
-/

namespace Anechoic.DbServer.create_database

@[imports] def imports : FormalSpec.SolutionImports :=
  [.module "libduckdb_sys"]

end Anechoic.DbServer.create_database

@[solution_function]
def create_database (exchange : Exchange) (native : NativeOperations) (database : DatabasePath) :
    DatabaseReply CreatedDatabase :=
  reply (create_at_unoccupied_path exchange native database)
```
