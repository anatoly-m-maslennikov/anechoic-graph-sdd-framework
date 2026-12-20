---
atom_family: SPEC
atom_id: AN-S-5338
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

project_readiness

## Purpose

Report whether the serving Project has reached readiness.

## Formal Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.RuntimeReadiness

def endpoint_identity : EndpointIdentity := ⟨.engineRuntime, "project_readiness", some .runtime_start_stop⟩
def endpoint_id : String := "EP17"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.Programmatic.RuntimeReadiness.access
```

## Formal Contract

```lean
def project_readiness (binding : Api.IpcBinding) : Api.IpcContract access :=
  Anechoic.Programmatic.RuntimeReadiness.contract binding
```

## Formal Solution

```lean
@[endpoint]
def project_readiness (state : RuntimeState) (scope : RuntimeScope) : ReadinessReply :=
  read_admitted_state state scope
```
