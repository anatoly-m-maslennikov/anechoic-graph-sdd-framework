---
atom_family: SPEC
atom_id: AN-S-5409
container:
  component: C221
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

view_save_existing

## Purpose

Save the SQL from an existing View.

## Identity

```lean
import ConsoleEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.workbench, "view_save_existing", .endpoint⟩
```

## Contract

```lean
def entryContract : Contract := viewSaveExisting
```

## Solution

```lean
def entrySolution : Option (List Step) :=
  (consoleSavedEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
