---
atom_family: SPEC
atom_id: AN-S-5349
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

find_files

## Identity

```lean
import RuntimeEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.fileAdapter, "find_files", .endpoint⟩
```

## Purpose

Enumerate the files admitted by the handle and selector.

## Contract declaration

```lean
def entryContract : Contract := find_files
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (storageEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
