---
atom_family: SPEC
atom_id: AN-S-5333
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

dispatch_processor

## Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EntryIdentity)
open Anechoic.Programmatic.RuntimeFormalDispatch

def entryIdentity : EntryIdentity := ⟨.engineRuntime, "dispatch_processor", .endpoint⟩
```

## Purpose

Send one queued Project trigger to the matching builder. The builder accepts the same attempt ID and reads its input Manifests. A lost acceptance leaves that attempt in flight.

## Contract declaration

```lean
def entryContract (binding : Api.IpcBinding) :
    RuntimeEndpoint.Contract Anechoic.Programmatic.RuntimeFormalDispatch.access :=
  Anechoic.Programmatic.RuntimeFormalDispatch.contract binding
```

## Solution declaration

```lean
@[solution_function]
def dispatch_processor (state : RuntimeState) (queue : Queue)
    (handoff : Component → IssuedTrigger → Handoff) (trace : String)
    (request : Request) : DispatchReply :=
  dispatch_owned_trigger state queue handoff trace request
```
