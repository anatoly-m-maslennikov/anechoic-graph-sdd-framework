---
atom_family: SPEC
atom_id: AN-S-5403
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

view_focus

## Purpose

Set the active View.

## Formal Identity

```lean
import ConsoleEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.workbench, "view_focus", .endpoint⟩
```

## Formal Contract

```lean
def entryContract : Contract := viewFocus
```

## Formal Solution

```lean
def entrySolution : Option (List Step) :=
  (consoleWorkspaceEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
