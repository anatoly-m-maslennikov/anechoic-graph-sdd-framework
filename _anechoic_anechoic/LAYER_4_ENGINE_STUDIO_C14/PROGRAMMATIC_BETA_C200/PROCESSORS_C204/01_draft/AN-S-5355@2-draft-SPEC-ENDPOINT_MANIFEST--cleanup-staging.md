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

Remove staging that no retained or in-flight work needs.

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
/-
Recheck the protected generations at settlement. Each loader deletes
its own eligible staging rows through the DB Adapter.
-/

def entrySolution : Option (List Step) :=
  (processorEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
