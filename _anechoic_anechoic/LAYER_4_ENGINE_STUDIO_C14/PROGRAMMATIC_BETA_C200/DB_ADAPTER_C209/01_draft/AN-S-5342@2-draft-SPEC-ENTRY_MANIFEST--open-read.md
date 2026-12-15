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
import RuntimeEntries
import StorageContract

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.dbAdapter, "open_read", .endpoint⟩
```

## Purpose

Give an admitted DB client a read-only handle.

## Contract declaration

```lean
def entryContract : Contract := open_read
def entryAcceptsError := accepts_db_adapter_error entryContract
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (storageEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
