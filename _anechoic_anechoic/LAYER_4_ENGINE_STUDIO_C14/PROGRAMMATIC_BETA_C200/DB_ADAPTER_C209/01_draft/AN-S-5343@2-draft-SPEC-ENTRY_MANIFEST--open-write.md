---
atom_family: SPEC
atom_id: AN-S-5343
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

open_write

## Identity

```lean
import C209

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbAdapter.Solution

def entryIdentity : EntryIdentity := ⟨.dbAdapter, "open_write", .endpoint⟩
```

## Purpose

Give an admitted DB client a read/write handle.

## Contract declaration

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) :=
  Anechoic.DbAdapter.open_write binding
```

## Solution declaration

```lean
@[solution_function]
def open_write (exchange : Exchange) (server : ServerCalls) (database : DatabasePath) :
    DatabaseReply (Connection .rw) :=
  open_on_server exchange server .rw database
```
