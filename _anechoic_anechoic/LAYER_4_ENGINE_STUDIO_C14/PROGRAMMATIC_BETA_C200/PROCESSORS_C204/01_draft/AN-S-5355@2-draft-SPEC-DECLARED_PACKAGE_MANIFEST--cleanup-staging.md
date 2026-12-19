---
atom_family: SPEC
atom_id: AN-S-5355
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

cleanup_staging

## Purpose

Reclaim staged generations that no Project work needs.

## Formal Identity

```lean
import PipelineEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.processors, "cleanup_staging", .endpoint⟩
```

## Formal Contract

```lean
def entryContract : Contract := cleanup_staging
```

## Formal Solution

```lean
def entrySolution : Option (List Step) :=
  (processorEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
