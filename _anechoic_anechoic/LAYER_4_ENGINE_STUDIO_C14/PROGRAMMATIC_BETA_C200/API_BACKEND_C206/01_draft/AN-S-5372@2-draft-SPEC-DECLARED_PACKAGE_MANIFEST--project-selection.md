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

Resolve the caller's Project binding.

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
