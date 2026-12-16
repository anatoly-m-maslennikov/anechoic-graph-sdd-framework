---
atom_family: SPEC
atom_id: AN-S-5418
container:
  component: C202
tier: 2
context:
  template: entry_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 1
  updated_at: '2026-12-05T15:38:27.321842+00:00'
---
## Summary

health

## Identity

```lean
import DbServerContract
import RuntimeEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.dbServer, "health", .endpoint⟩
```

## Purpose

Report DB Server readiness to Engine Runtime.

## Contract declaration

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) :=
  Anechoic.DbServer.health binding
```

## Solution declaration

```lean
@[solution_function]
def health : Option (List Step) :=
  (storageEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
