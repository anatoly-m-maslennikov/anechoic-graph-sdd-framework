---
atom_family: SPEC
atom_id: AN-S-5365
container:
  component: C217
tier: 2
context:
  template: entry_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---
## Summary

publish_audit

## Identity

```lean
import PipelineEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.atomProjection, "publish_audit", .endpoint⟩
```

## Purpose

Publish audited findings for the admitted coverage.

## Contract declaration

```lean
def entryContract : Contract := publish_audit
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (processorEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
