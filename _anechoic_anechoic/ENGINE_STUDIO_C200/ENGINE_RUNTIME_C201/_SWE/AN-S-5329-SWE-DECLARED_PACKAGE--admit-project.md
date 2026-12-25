---
atom_family: SPEC
atom_id: AN-S-5329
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

admit_project

## Purpose

Bind an enabled Project to its admitted Runtime using the settings and Manifest already read by Engine Runtime.

## Formal Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EndpointIdentity)
open Anechoic.Programmatic.RuntimeProjectAdmission

def endpoint_identity : EndpointIdentity := ⟨.engineRuntime, "admit_project", some .runtime_start_stop⟩
def endpoint_id : String := "EP10"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.Programmatic.RuntimeEndpoint.access
```

## Formal Contract

```lean
def admit_project (binding : Api.IpcBinding) : RuntimeEndpoint.Contract access :=
  Anechoic.Programmatic.RuntimeProjectAdmission.contract binding
```

## Formal Solution

```lean
@[endpoint]
def admit_project (inputs : StartupInputs) (registry : ServingRegistry) (trace : String)
    (request : Request) : RuntimeEndpoint.Reply ProjectAdmission :=
  admit_enabled_project inputs registry trace request
```
