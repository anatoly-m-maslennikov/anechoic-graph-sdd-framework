---
atom_family: SPEC
atom_id: AN-S-5355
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

cleanup_staging

## Purpose

Recheck retained generations at settlement. Each Loader uses the DB
Adapter to remove its own staging rows when no work needs them.

## Identity

```lean
import PipelineEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.processors, "cleanup_staging", .endpoint⟩
```

## Contract

```lean
def entryContract : Contract := cleanup_staging
```

## Solution

```lean
def entrySolution : Option (List Step) :=
  (processorEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
