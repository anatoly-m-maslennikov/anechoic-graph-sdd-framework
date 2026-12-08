---
atom_family: SPEC
atom_id: AN-S-5370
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

tool_catalog

## Identity

```lean
import ServiceEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.apiBackend, "tool_catalog", .endpoint⟩
```

## Purpose

Describe the tools exposed for the admitted Project.

## Contract declaration

```lean
def entryContract : Contract := tool_catalog
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (backendEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
