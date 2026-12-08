---
atom_family: SPEC
atom_id: AN-S-5383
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

query_run_saved

## Identity

```lean
import ConsoleEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.workbench, "query_run_saved", .endpoint⟩
```

## Purpose

Run read-only SQL and save its SQL definition.

## Contract declaration

```lean
def entryContract : Contract := queryRunSaved
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (consoleQueryEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
