---
atom_family: SPEC
atom_id: AN-S-5396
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

workspace_list

## Purpose

List available Workspaces.

## Formal Identity

```lean
import ConsoleEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def endpoint_identity : EndpointIdentity := ⟨.workbench, "workspace_list", some .end_user_request⟩
```

## Formal Contract

```lean
def entryContract : Contract := workspaceList
```

## Formal Solution

```lean
def entrySolution : Option (List Step) :=
  (consoleWorkspaceEntries.find? (fun candidate => candidate.identity == endpoint_identity.key)).map (·.solution)
```
