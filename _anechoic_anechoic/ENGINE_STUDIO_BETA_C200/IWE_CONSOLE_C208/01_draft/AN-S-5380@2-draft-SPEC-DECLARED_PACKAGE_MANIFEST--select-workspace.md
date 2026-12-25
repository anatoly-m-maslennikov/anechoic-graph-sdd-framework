---
atom_family: SPEC
atom_id: AN-S-5380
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

select_workspace

## Purpose

Select a Workspace in the current Project.

## Formal Identity

```lean
import ServiceEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def endpoint_identity : EndpointIdentity := ⟨.iweConsole, "select_workspace", some .end_user_request⟩
```

## Formal Contract

```lean
def entryContract : Contract := select_workspace
```

## Formal Solution

```lean
def entrySolution : Option (List Step) :=
  (clientEntries.find? (fun candidate => candidate.identity == endpoint_identity.key)).map (·.solution)
```
