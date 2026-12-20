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

Stop the Project loaders. Release the Project binding after the serving
owner confirms shutdown of that Runtime and its watcher.

## Formal Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EndpointIdentity)
open Anechoic.Programmatic.RuntimeStop

def endpoint_identity : EndpointIdentity := ⟨.engineRuntime, "stop_project", some .runtime_start_stop⟩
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
def stop_project (admission : RuntimeProjectAdmission.ProjectAdmission)
    (registry : ServingRegistry) (state : RuntimeState)
    (stop_loaders : RuntimeEndpoint.StopLoadersRequest → RuntimeEndpoint.Reply Unit)
    (stop : RuntimeScope → OwnerObservation) (trace : String)
    (scope : RuntimeScope) : RuntimeEndpoint.Reply StoppedProject :=
  stop_owned_project admission registry state stop_loaders stop trace scope
```
