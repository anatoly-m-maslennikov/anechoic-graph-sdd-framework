---
atom_family: SPEC
atom_id: AN-S-5333
container:
  component: C201
tier: 2
context:
  template: endpoint_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

dispatch_processor

## Purpose

Send one queued Project trigger to the matching builder. The builder accepts the same attempt ID and reads its input Manifests
from the committed Atom projection that Runtime admitted. A lost acceptance leaves that attempt in flight.

After the Model builder confirms its commit for a Model change, queue
Structure and Formal Spec. Dispatch them in that order on the admitted
projection. Every confirmed Structure commit queues Formal Spec,
including after a Structure-only change. Merge any existing Formal
Spec trigger for the same Project. A later Model trigger waits for the
current chain to settle.

## Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EntryIdentity)
open Anechoic.Programmatic.RuntimeFormalDispatch

def entryIdentity : EntryIdentity := ⟨.engineRuntime, "dispatch_processor", .endpoint⟩
```

## Contract

```lean
def entryContract (binding : Api.IpcBinding) :
    RuntimeEndpoint.Contract Anechoic.Programmatic.RuntimeFormalDispatch.access :=
  Anechoic.Programmatic.RuntimeFormalDispatch.contract binding
```

## Solution

```lean
@[solution_function]
def dispatch_processor (state : RuntimeState) (projection : Anechoic.Programmatic.Endpoint.AtomProjectionCommit) (queue : Queue)
    (handoff : Component → IssuedTrigger → Handoff) (trace : String)
    (request : Request) : DispatchReply :=
  dispatch_owned_trigger state projection queue handoff trace request
```
