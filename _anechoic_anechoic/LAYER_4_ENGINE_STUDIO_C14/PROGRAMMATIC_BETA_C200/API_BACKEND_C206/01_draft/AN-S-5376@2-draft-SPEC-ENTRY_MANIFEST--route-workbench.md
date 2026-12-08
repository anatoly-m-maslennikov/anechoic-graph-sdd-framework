---
atom_family: SPEC
atom_id: AN-S-5376
container:
  component: C206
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

route_workbench

## Identity

```lean
import ServiceEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.apiBackend, "route_workbench", .endpoint⟩
```

## Purpose

Forward an IWE Console Services request to its owner.

## Contract declaration

```lean
def entryContract : Contract := route_workbench
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (backendEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
