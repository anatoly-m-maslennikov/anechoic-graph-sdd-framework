---
atom_family: SPEC
atom_id: AN-S-5398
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

view_create

## Purpose

Create an empty View in the Workspace.

## Formal Identity

```lean
import ConsoleEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def endpoint_identity : EndpointIdentity := ⟨.workbench, "view_create", some .end_user_request⟩
```

## Formal Contract

```lean
def entryContract : Contract := viewCreate
```

## Formal Solution

```lean
def entrySolution : Option (List Step) :=
  (consoleWorkspaceEntries.find? (fun candidate => candidate.identity == endpoint_identity.key)).map (·.solution)
```
