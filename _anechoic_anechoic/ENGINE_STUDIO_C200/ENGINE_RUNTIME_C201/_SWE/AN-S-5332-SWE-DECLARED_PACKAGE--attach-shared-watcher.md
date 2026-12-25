---
atom_family: SPEC
atom_id: AN-S-5332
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

attach_shared_watcher

## Purpose

Give an admitted Loader the existing Project watcher and the roots in its subscription.

## Formal Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EndpointIdentity)
open Anechoic.Programmatic.RuntimeWatcher

def endpoint_identity : EndpointIdentity := ⟨.engineRuntime, "attach_shared_watcher", some .runtime_start_stop⟩
def endpoint_id : String := "EP13"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.Programmatic.RuntimeEndpoint.access
```

## Formal Contract

```lean
def attach_shared_watcher (binding : Api.IpcBinding) : RuntimeEndpoint.Contract access :=
  Anechoic.Programmatic.RuntimeWatcher.contract binding
```

## Formal Solution

```lean
@[endpoint]
def attach_shared_watcher (registry : ServingRegistry) (state : RuntimeState)
    (caller : Api.Caller) (trace : String) (request : Request) :
    RuntimeEndpoint.Reply Subscription :=
  subscribe_admitted_watcher registry state caller trace request
```
