---
atom_family: SPEC
atom_id: AN-S-5374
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

discover_tool_metadata

## Identity

```lean
import ServiceEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.apiBackend, "discover_tool_metadata", .endpoint⟩
```

## Purpose

Read Tool descriptors for discovery.

## Contract declaration

```lean
def entryContract : Contract := discover_tool_metadata
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (backendEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
