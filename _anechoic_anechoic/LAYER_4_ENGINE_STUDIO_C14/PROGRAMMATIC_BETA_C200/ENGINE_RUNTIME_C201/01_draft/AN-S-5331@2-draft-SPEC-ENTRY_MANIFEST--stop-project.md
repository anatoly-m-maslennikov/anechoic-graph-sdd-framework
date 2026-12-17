---
atom_family: SPEC
atom_id: AN-S-5331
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

stop_project

## Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EntryIdentity)
open Anechoic.Programmatic.RuntimeStop

def entryIdentity : EntryIdentity := ⟨.engineRuntime, "stop_project", .endpoint⟩
```

## Purpose

Release the Project binding after the serving owner confirms shutdown of that Runtime and its watcher.

## Contract declaration

```lean
def entryContract (binding : Api.IpcBinding) : RuntimeEndpoint.Contract :=
  Anechoic.Programmatic.RuntimeStop.contract binding
```

## Solution declaration

```lean
@[solution_function]
def stop_project (registry : ServingRegistry) (state : RuntimeState)
    (stop : RuntimeScope → OwnerObservation) (trace : String)
    (scope : RuntimeScope) : RuntimeEndpoint.Reply StoppedProject :=
  stop_owned_project registry state stop trace scope
```
