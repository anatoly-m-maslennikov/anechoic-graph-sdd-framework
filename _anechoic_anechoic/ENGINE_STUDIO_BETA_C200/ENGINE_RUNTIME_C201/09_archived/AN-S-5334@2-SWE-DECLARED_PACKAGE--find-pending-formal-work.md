---
atom_family: SPEC
atom_id: AN-S-5334
container:
  component: C201
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: archived
  version: 2
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

find_pending_formal_work

## Purpose

Compare Current and Last handled formal-section hashes for the admitted Project. Return one trigger per changed builder, in Model, Structure, Formal Spec order.

## Formal Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EndpointIdentity FormalTrigger)
open Anechoic.Programmatic.RuntimeHashDiscovery

def endpoint_identity : EndpointIdentity := ⟨.engineRuntime, "find_pending_formal_work", some .background⟩
def endpoint_id : String := "EP15"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.Programmatic.RuntimeHashDiscovery.access
```

## Formal Contract

```lean
def find_pending_formal_work (binding : Api.IpcBinding) :
    RuntimeEndpoint.Contract access :=
  Anechoic.Programmatic.RuntimeHashDiscovery.contract binding
```

## Formal Solution

```lean
@[endpoint]
def find_pending_formal_work (state : RuntimeState) (read : ReadHashes) (trace : String)
    (scope : RuntimeScope) : RuntimeEndpoint.Reply (List FormalTrigger) :=
  discover_owned_triggers state read trace scope
```
