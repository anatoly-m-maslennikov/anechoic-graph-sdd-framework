---
atom_family: SPEC
atom_id: AN-S-5377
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

mcp_list_tools

## Identity

```lean
import ServiceEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.mcp, "mcp_list_tools", .endpoint⟩
```

## Purpose

Present the Backend tools that MCP can expose.

## Contract declaration

```lean
def entryContract : Contract := mcp_list_tools
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (clientEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
