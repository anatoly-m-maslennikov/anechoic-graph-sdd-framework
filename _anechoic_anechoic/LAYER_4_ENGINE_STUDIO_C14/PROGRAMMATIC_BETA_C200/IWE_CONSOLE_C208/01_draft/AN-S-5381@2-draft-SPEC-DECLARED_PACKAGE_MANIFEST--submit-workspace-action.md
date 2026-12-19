---
atom_family: SPEC
atom_id: AN-S-5381
container:
  component: C208
tier: 2
context:
  template: declared_package_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

submit_workspace_action

## Purpose

Submit a Workspace action to the Backend.

## Identity

```lean
import ServiceEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.iweConsole, "submit_workspace_action", .endpoint⟩
```

## Contract

```lean
def entryContract : Contract := submit_workspace_action
```

## Solution

```lean
def entrySolution : Option (List Step) :=
  (clientEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
