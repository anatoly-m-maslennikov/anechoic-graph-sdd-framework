---
atom_family: SPEC
atom_id: AN-S-5378
container:
  component: C207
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

mcp_call_tool

## Identity

```lean
import ServiceEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.mcp, "mcp_call_tool", .endpoint⟩
```

## Purpose

Forward one admitted client Tool invocation.

## Contract declaration

```lean
def entryContract : Contract := mcp_call_tool
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (clientEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
