---
atom_family: SPEC
atom_id: AN-S-5342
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

open_read

## Identity

```lean
import DbAdapterContract
import RuntimeEntries
import StorageContract

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.dbAdapter, "open_read", .endpoint⟩
```

## Purpose

Give an admitted DB client a read-only handle.

## Contract declaration

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) :=
  Anechoic.DbAdapter.open_read binding
```

## Solution declaration

```lean
@[solution_function]
def open_read : Option (List Step) :=
  (storageEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
