---
atom_family: SPEC
atom_id: AN-S-5334
container:
  component: C201
tier: 2
context:
  template: declared_package_manifest
  viewpoint: SWE
state:
  status: active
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
open Anechoic.Programmatic.Endpoint (EntryIdentity FormalTrigger)
open Anechoic.Programmatic.RuntimeHashDiscovery

def entryIdentity : EntryIdentity := ⟨.engineRuntime, "find_pending_formal_work", .endpoint⟩
```

## Formal Contract

```lean
def entryContract (binding : Api.IpcBinding) :
    RuntimeEndpoint.Contract Anechoic.Programmatic.RuntimeHashDiscovery.access :=
  Anechoic.Programmatic.RuntimeHashDiscovery.contract binding
```

## Formal Solution

```lean
@[endpoint]
def find_pending_formal_work (state : RuntimeState) (read : ReadHashes) (trace : String)
    (scope : RuntimeScope) : RuntimeEndpoint.Reply (List FormalTrigger) :=
  discover_owned_triggers state read trace scope
```
