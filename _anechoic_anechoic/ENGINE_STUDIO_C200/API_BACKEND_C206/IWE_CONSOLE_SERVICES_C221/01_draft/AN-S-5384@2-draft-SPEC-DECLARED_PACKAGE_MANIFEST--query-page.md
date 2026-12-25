---
atom_family: SPEC
atom_id: AN-S-5384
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

query_page

## Purpose

Read the requested page of a retained Result.

## Formal Identity

```lean
import ConsoleEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def endpoint_identity : EndpointIdentity := ⟨.workbench, "query_page", some .end_user_request⟩
```

## Formal Contract

```lean
def entryContract : Contract := queryPage
```

## Formal Solution

```lean
def entrySolution : Option (List Step) :=
  (consoleQueryEntries.find? (fun candidate => candidate.identity == endpoint_identity.key)).map (·.solution)
```
