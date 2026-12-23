---
atom_family: SPEC
atom_id: AN-S-5372
container:
  component: C206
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

project_selection

## Purpose

Resolve the caller's Project binding. One Backend and one MCP process in
one container serve multiple explicitly admitted Project owners. Select only
an exact Project root and instance pair; never substitute another Project.
Authenticate the caller's authority for that pair before consulting C201.
Read current Project readiness from C201 for each request. An unavailable
Project cannot make a different admitted Project unavailable. Process health
and MCP ping are not Project readiness. The shared-routing milestone uses
read-only readiness; it does not enable C218 tools.

## Formal Identity

```lean
import ServiceEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def endpoint_identity : EndpointIdentity := ⟨.apiBackend, "project_selection", some .service⟩
```

## Formal Contract

```lean
def entryContract : Contract := project_selection
```

## Formal Solution

```lean
def entrySolution : Option (List Step) :=
  (backendEntries.find? (fun candidate => candidate.identity == endpoint_identity.key)).map (·.solution)
```
