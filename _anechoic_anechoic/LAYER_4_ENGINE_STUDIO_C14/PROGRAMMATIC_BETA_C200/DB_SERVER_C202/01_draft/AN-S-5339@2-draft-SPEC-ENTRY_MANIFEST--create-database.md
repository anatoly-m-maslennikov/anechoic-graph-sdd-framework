---
atom_family: SPEC
atom_id: AN-S-5339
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

create_database

## Identity

```lean
import C202

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbServer.Solution

def entryIdentity : EntryIdentity := ⟨.dbServer, "create_database", .endpoint⟩
```

## Purpose

Provision a new database at the admitted target.

## Contract declaration

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) :=
  Anechoic.DbServer.create_database binding
```

## Solution declaration

```lean
@[solution_function]
def create_database (exchange : Exchange) (native : NativeOperations) (database : DatabasePath) :
    DatabaseReply CreatedDatabase :=
  reply (create_at_unoccupied_path exchange native database)
```
