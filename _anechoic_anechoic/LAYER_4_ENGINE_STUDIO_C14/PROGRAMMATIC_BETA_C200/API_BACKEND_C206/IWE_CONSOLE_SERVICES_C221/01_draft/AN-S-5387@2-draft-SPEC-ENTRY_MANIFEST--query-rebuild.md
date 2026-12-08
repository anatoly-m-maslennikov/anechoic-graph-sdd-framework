---
atom_family: SPEC
atom_id: AN-S-5387
container:
  component: C221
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

query_rebuild

## Identity

```lean
import ConsoleEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.workbench, "query_rebuild", .endpoint⟩
```

## Purpose

Rebuild admitted data, then refresh affected Results.

## Contract declaration

```lean
def entryContract : Contract := queryRebuild
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (consoleQueryEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
