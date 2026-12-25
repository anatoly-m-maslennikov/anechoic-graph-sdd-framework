---
atom_family: SPEC
atom_id: AN-S-5330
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

start_project

## Purpose

Accept startup for the admitted Project. Report readiness after Engine Runtime records the committed foreground projection.

## Formal Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EndpointIdentity)
open Anechoic.Programmatic.RuntimeStart
open Anechoic.Programmatic.RuntimeProjectAdmission (ProjectAdmission)

def endpoint_identity : EndpointIdentity := ⟨.engineRuntime, "start_project", some .runtime_start_stop⟩
def endpoint_id : String := "EP11"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.Programmatic.RuntimeEndpoint.access
```

## Formal Contract

```lean
def start_project (binding : Api.IpcBinding) : RuntimeEndpoint.Contract access :=
  Anechoic.Programmatic.RuntimeStart.contract binding
```

## Formal Solution

```lean
@[endpoint]
def start_project (installed : InstalledFramework) (admission : ProjectAdmission)
    (registry : ServingRegistry) (state : RuntimeState) (trace : String) (request : Request) :
    RuntimeEndpoint.Reply StartedProject :=
  start_admitted_project installed admission registry state trace request
```
