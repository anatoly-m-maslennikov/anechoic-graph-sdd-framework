---
atom_family: SPEC
atom_id: AN-S-5338
container:
  component: C201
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

project_readiness

## Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.RuntimeReadiness

def entryIdentity : EntryIdentity := ⟨.engineRuntime, "project_readiness", .endpoint⟩
```

## Purpose

Report whether the serving Project has reached readiness.

## Contract declaration

```lean
def entryContract (binding : Api.IpcBinding) : Api.IpcContract Anechoic.Programmatic.RuntimeReadiness.access :=
  Anechoic.Programmatic.RuntimeReadiness.contract binding
```

## Solution declaration

```lean
@[solution_function]
def project_readiness (state : RuntimeState) (scope : RuntimeScope) : ReadinessReply :=
  read_admitted_state state scope
```
