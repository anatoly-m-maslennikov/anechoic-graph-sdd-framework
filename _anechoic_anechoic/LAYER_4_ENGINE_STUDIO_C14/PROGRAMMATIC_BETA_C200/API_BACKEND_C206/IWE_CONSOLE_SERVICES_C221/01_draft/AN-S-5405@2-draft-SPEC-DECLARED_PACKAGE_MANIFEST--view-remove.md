---
atom_family: SPEC
atom_id: AN-S-5405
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

view_remove

## Purpose

Remove the View and settle Result cleanup.

## Formal Identity

```lean
import ConsoleEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.workbench, "view_remove", .endpoint⟩
```

## Formal Contract

```lean
def entryContract : Contract := viewRemove
```

## Formal Solution

```lean
def entrySolution : Option (List Step) :=
  (consoleWorkspaceEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
