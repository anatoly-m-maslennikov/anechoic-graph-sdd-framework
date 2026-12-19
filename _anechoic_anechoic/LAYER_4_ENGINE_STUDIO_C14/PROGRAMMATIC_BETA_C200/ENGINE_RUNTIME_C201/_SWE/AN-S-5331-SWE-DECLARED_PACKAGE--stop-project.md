---
atom_family: SPEC
atom_id: AN-S-5331
container:
  component: C201
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: active
  version: 2
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

stop_project

## Purpose

Release the Project binding after the serving owner confirms shutdown of that Runtime and its watcher.

## Formal Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EntryIdentity)
open Anechoic.Programmatic.RuntimeStop

def entryIdentity : EntryIdentity := ⟨.engineRuntime, "stop_project", .endpoint⟩
def endpoint_id : String := "EP12"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.Programmatic.RuntimeEndpoint.access
```

## Formal Contract

```lean
def stop_project (binding : Api.IpcBinding) : RuntimeEndpoint.Contract access :=
  Anechoic.Programmatic.RuntimeStop.contract binding
```

## Formal Solution

```lean
@[endpoint]
def stop_project (registry : ServingRegistry) (state : RuntimeState)
    (stop : RuntimeScope → OwnerObservation) (trace : String)
    (scope : RuntimeScope) : RuntimeEndpoint.Reply StoppedProject :=
  stop_owned_project registry state stop trace scope
```
