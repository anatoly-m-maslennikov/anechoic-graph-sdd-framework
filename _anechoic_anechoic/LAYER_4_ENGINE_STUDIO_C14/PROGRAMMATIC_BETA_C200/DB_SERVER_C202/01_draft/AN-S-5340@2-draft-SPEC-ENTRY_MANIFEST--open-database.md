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
import RuntimeEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.dbServer, "open_database", .endpoint⟩
```

## Purpose

Open the admitted database with the selected access mode.

## Contract declaration

```lean
def entryContract : Contract := open_database
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (storageEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
