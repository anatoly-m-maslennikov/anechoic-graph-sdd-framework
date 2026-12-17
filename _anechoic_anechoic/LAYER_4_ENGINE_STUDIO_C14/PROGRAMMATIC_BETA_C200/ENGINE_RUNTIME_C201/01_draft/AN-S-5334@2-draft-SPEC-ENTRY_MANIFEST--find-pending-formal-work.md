---
atom_family: SPEC
atom_id: AN-S-5334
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

find_pending_formal_work

## Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EntryIdentity FormalTrigger)
open Anechoic.Programmatic.RuntimeHashDiscovery

def entryIdentity : EntryIdentity := ⟨.engineRuntime, "find_pending_formal_work", .endpoint⟩
```

## Purpose

Compare Current and Last handled formal-section hashes for the admitted Project. Return one trigger per changed builder, in Model, Structure, Formal Spec order.

## Contract declaration

```lean
def entryContract (binding : Api.IpcBinding) :
    RuntimeEndpoint.Contract Anechoic.Programmatic.RuntimeHashDiscovery.access :=
  Anechoic.Programmatic.RuntimeHashDiscovery.contract binding
```

## Solution declaration

```lean
@[solution_function]
def find_pending_formal_work (state : RuntimeState) (read : ReadHashes) (trace : String)
    (scope : RuntimeScope) : RuntimeEndpoint.Reply (List FormalTrigger) :=
  discover_owned_triggers state read trace scope
```
