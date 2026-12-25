---
atom_family: SPEC
atom_id: AN-S-5356
container:
  component: C204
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

apply_retention

## Purpose

Apply Project database retention through the table owners. Each owner
deletes its own eligible rows and confirms the result.

## Formal Identity

```lean
import PipelineEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def endpoint_identity : EndpointIdentity := ⟨.processors, "apply_retention", some .background⟩
```

## Formal Contract

```lean
def entryContract : Contract := apply_retention
```

## Formal Solution

```lean
def entrySolution : Option (List Step) :=
  (processorEntries.find? (fun candidate => candidate.identity == endpoint_identity.key)).map (·.solution)
```
