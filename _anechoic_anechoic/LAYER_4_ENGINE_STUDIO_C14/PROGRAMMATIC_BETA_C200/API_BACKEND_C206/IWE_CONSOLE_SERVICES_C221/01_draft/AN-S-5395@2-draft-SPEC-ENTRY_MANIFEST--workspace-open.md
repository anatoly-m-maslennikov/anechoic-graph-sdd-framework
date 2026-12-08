---
atom_family: SPEC
atom_id: AN-S-5395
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

workspace_open

## Identity

```lean
import ConsoleEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.workbench, "workspace_open", .endpoint⟩
```

## Purpose

Open the session's Project Workspace.

## Contract declaration

```lean
def entryContract : Contract := workspaceOpen
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (consoleWorkspaceEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
