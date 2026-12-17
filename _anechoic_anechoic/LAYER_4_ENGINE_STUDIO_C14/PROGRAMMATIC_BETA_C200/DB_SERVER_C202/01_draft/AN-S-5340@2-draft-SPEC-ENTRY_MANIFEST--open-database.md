---
atom_family: SPEC
atom_id: AN-S-5340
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

open_database

## Identity

```lean
import C202

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbServer.Solution

def entryIdentity : EntryIdentity := ⟨.dbServer, "open_database", .endpoint⟩
```

## Purpose

Open the admitted database with the selected access mode.

## Contract declaration

Return the existing connection for the requested path and access mode
when this server instance already opened it. Otherwise open once and
retain the connection until the server stops.

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) (mode : FormalSpec.AccessMode) :=
  Anechoic.DbServer.open_database binding mode
```

## Solution declaration

```lean
@[solution_function]
def open_database (exchange : Exchange) (native : NativeOperations) (registry : ConnectionRegistry)
    (mode : FormalSpec.AccessMode) (database : DatabasePath) :
    ConnectionRegistry × DatabaseReply (Connection mode) :=
  match open_in_requested_mode exchange native registry mode database with
  | .ok (updated, connection) => (updated, reply (.ok connection))
  | .error error => (registry, reply (.error error))
```
