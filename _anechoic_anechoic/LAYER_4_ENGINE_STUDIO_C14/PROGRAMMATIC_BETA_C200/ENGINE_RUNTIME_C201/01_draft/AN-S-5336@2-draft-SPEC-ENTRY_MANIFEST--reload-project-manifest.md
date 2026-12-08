---
atom_family: SPEC
atom_id: AN-S-5336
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

reload_project_manifest

## Identity

```lean
import RuntimeEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.engineRuntime, "reload_project_manifest", .endpoint⟩
```

## Purpose

Apply committed Project Manifest settings.

## Contract declaration

```lean
def entryContract : Contract := reload_project_manifest
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (runtimeEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
