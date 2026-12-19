---
atom_family: SPEC
atom_id: AN-S-5408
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

query_saved_list

## Purpose

List saved SQL definitions.

## Formal Identity

```lean
import ConsoleEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.workbench, "query_saved_list", .endpoint⟩
```

## Formal Contract

```lean
def entryContract : Contract := querySavedList
```

## Formal Solution

```lean
def entrySolution : Option (List Step) :=
  (consoleSavedEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
