---
atom_family: SPEC
atom_id: AN-S-5375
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

export_openapi

## Identity

```lean
import ServiceEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.apiBackend, "export_openapi", .endpoint⟩
```

## Purpose

Export the admitted Backend API description.

## Contract declaration

```lean
def entryContract : Contract := export_openapi
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (backendEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
