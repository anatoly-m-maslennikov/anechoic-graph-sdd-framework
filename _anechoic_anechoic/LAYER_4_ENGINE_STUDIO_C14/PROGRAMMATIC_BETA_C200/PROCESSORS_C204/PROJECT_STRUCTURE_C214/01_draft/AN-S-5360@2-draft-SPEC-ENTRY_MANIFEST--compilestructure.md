---
atom_family: SPEC
atom_id: AN-S-5360
container:
  component: C214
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

compileStructure

## Identity

```lean
import EndpointAdmission
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.projectStructure, "compileStructure", .endpoint⟩
```

## Purpose

Publish `canon.mrt_project`, `canon.mrt_components`, and
`canon.mrt_endpoints`. Canon records the build attempt and diagnostics.
The reply includes warnings for skipped identities and their dependents.

## Contract declaration

```lean
def entryContract : Contract := endpointContract compileStructure
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  ((admittedComponentInventory .projectStructure).direct.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
