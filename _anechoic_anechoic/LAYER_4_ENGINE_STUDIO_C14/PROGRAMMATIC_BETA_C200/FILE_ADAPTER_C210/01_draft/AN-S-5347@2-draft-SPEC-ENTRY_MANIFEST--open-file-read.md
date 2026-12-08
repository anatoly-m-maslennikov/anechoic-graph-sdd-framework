---
atom_family: SPEC
atom_id: AN-S-5347
container:
  component: C210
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

open_file_read

## Identity

```lean
import RuntimeEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.fileAdapter, "open_file_read", .endpoint⟩
```

## Purpose

Give an admitted client read-only Project file access.

## Contract declaration

```lean
def entryContract : Contract := open_file_read
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (storageEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
