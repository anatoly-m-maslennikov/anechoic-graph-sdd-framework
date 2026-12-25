---
atom_family: SPEC
atom_id: AN-S-5407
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

query_load

## Purpose

Load a named Bookmark or saved View.

## Formal Identity

```lean
import ConsoleEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def endpoint_identity : EndpointIdentity := ⟨.workbench, "query_load", some .end_user_request⟩
```

## Formal Contract

```lean
def entryContract : Contract := queryLoad
```

## Formal Solution

```lean
def entrySolution : Option (List Step) :=
  (consoleSavedEntries.find? (fun candidate => candidate.identity == endpoint_identity.key)).map (·.solution)
```
