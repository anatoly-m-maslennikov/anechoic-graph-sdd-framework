---
atom_family: SPEC
atom_id: AN-S-5363
container:
  component: C216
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

check_spec_bind

## Identity

```lean
import PipelineEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.implementationAnalysis, "check_spec_bind", .endpoint⟩
```

## Purpose

Compare bound implementation with the governing formal Spec.

A site bound to an Endpoint whose Formal Spec was skipped is unverified.
Keep the source path, occurrence and exact Endpoint ID. Establish the skip
from the Formal Spec build diagnostics on the comparison basis. An unresolved
binding stays unresolved. A verified denial stays a conformance violation.

## Contract declaration

```lean
def entryContract : Contract := check_spec_bind
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  (processorEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
