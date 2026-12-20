---
atom_family: SPEC
atom_id: AN-S-5333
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

dispatch_processor

## Purpose

Dispatch the queued builder on the admitted Atom projection. Retain the
same attempt when its acceptance is unknown.

## Formal Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EndpointIdentity)
open Anechoic.Programmatic.RuntimeFormalDispatch

def endpoint_identity : EndpointIdentity := ⟨.engineRuntime, "dispatch_processor", some .background⟩
def endpoint_id : String := "EP14"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.Programmatic.RuntimeFormalDispatch.access
```

## Formal Contract

```lean
def dispatch_processor (binding : Api.IpcBinding) :
    RuntimeEndpoint.Contract access :=
  Anechoic.Programmatic.RuntimeFormalDispatch.contract binding
```

## Formal Solution

```lean
@[endpoint]
def dispatch_processor (state : RuntimeState) (projection : Anechoic.Programmatic.Endpoint.AtomProjectionCommit) (queue : Queue)
    (handoff : Component → IssuedTrigger → Handoff) (trace : String)
    (request : Request) : DispatchReply :=
  dispatch_owned_trigger state projection queue handoff trace request
```
