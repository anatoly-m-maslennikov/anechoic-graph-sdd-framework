---
atom_family: SPEC
atom_id: AN-S-5332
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

attach_shared_watcher

## Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EntryIdentity)
open Anechoic.Programmatic.RuntimeWatcher

def entryIdentity : EntryIdentity := ⟨.engineRuntime, "attach_shared_watcher", .endpoint⟩
```

## Purpose

Give an admitted Loader the existing Project watcher and the roots in its subscription.

## Contract declaration

```lean
def entryContract (binding : Api.IpcBinding) : RuntimeEndpoint.Contract :=
  Anechoic.Programmatic.RuntimeWatcher.contract binding
```

## Solution declaration

```lean
@[solution_function]
def attach_shared_watcher (registry : ServingRegistry) (state : RuntimeState)
    (caller : Api.Caller) (trace : String) (request : Request) :
    RuntimeEndpoint.Reply Subscription :=
  subscribe_admitted_watcher registry state caller trace request
```
