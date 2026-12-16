---
atom_family: SPEC
atom_id: AN-S-5346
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

provision_database

## Identity

```lean
import DbAdapterContract
import RuntimeEntries
import StorageContract

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.dbAdapter, "provision_database", .endpoint⟩
```

## Purpose

Forward authorized database creation to the DB Server.

## Contract declaration

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) :=
  Anechoic.DbAdapter.provision_database binding
```

## Solution declaration

```lean
@[solution_function]
def provision_database : Option (List Step) :=
  (storageEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
