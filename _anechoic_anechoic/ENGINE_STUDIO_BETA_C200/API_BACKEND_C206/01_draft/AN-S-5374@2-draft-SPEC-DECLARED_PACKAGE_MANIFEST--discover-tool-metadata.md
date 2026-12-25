---
atom_family: SPEC
atom_id: AN-S-5374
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

discover_tool_metadata

## Purpose

Read Tool descriptors for discovery.

## Formal Identity

```lean
import ServiceEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def endpoint_identity : EndpointIdentity := ⟨.apiBackend, "discover_tool_metadata", some .service⟩
```

## Formal Contract

```lean
def entryContract : Contract := discover_tool_metadata
```

## Formal Solution

```lean
def entrySolution : Option (List Step) :=
  (backendEntries.find? (fun candidate => candidate.identity == endpoint_identity.key)).map (·.solution)
```
