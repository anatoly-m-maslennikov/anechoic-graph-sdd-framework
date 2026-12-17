---
atom_family: SPEC
atom_id: AN-S-5362
container:
  component: C216
tier: 2
context:
  template: endpoint_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

publish_as_is

## Purpose

Build the As-Is graph from `implementation_loader.stg_realization` and
publish it in `realization_processor.mrt_realization`.

## Identity

```lean
import EndpointAdmission
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.implementationAnalysis, "publish_as_is", .endpoint⟩
```

## Contract

```lean
def entryContract : Contract := endpointContract publish_as_is
```

## Solution

```lean
/-
Startup

Engine Runtime calls `publish_as_is` when staged implementation facts need
publication. A one-shot worker returns the Realization Graph publication outcome.
-/

def entrySolution : Option (List Step) :=
  ((admittedComponentInventory .implementationAnalysis).direct.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
