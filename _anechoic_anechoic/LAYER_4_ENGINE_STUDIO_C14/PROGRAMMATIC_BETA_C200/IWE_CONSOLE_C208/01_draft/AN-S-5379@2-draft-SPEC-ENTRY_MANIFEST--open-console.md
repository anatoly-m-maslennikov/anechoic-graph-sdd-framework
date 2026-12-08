---
atom_family: SPEC
atom_id: AN-S-5379
container:
  component: C208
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

open_console

## Identity

```lean
import ServiceEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.iweConsole, "open_console", .endpoint⟩
```

## Purpose

Open the browser Console for the selected Project.

## Contract declaration

```lean
def entryContract : Contract := open_console
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (clientEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
