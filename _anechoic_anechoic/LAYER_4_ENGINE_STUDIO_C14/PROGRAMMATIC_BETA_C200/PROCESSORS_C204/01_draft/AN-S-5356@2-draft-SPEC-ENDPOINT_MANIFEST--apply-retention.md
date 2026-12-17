---
atom_family: SPEC
atom_id: AN-S-5356
container:
  component: C204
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

apply_retention

## Purpose

Apply the Project database retention policy.

## Identity

```lean
import PipelineEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.processors, "apply_retention", .endpoint⟩
```

## Contract

```lean
def entryContract : Contract := apply_retention
```

## Solution

```lean
/-
Coordinate retention using the applicable policy and table owners.
Each owner performs its own row deletes and confirms the outcome.
-/

def entrySolution : Option (List Step) :=
  (processorEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
