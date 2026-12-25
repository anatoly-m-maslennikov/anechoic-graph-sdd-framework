---
atom_family: SPEC
atom_id: AN-S-5375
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

export_openapi

## Purpose

Export the admitted Backend API description.

## Formal Identity

```lean
import ServiceEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def endpoint_identity : EndpointIdentity := ⟨.apiBackend, "export_openapi", some .end_user_request⟩
```

## Formal Contract

```lean
def entryContract : Contract := export_openapi
```

## Formal Solution

```lean
def entrySolution : Option (List Step) :=
  (backendEntries.find? (fun candidate => candidate.identity == endpoint_identity.key)).map (·.solution)
```
