---
atom_family: SPEC
atom_id: AN-S-5331
container:
  component: C201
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

stop_project

## Identity

```lean
import RuntimeEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.engineRuntime, "stop_project", .endpoint⟩
```

## Purpose

Settle shutdown of the admitted serving Runtime.

## Contract declaration

```lean
def entryContract : Contract := stop_project
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (runtimeEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
