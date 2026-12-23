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
  status: draft
  version: 3
  updated_at: '2026-12-23T05:14:57Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5334@2
---

## Summary

find_pending_formal_work

## Purpose

Compare Current and Last handled formal-section hashes for the admitted Project. Return one trigger per changed builder, in Model, Structure, Formal Spec order.

Use Runtime's issued read-only grant to read C217's current formal hashes and the applied hashes owned by C213, C214, and C215, respectively `canon.ops_model_applied`, `canon.ops_structure_applied`, and `canon.ops_formal_spec_applied`. Retain the source builder in the applied union. Reject an invalid snapshot if a hash is stored under the wrong builder, a section cannot be routed, or a key is duplicated. Neither Runtime nor the read union creates, alters, or writes any Canon table.

## Formal Identity

```lean
import C201
import RuntimeHashDiscoveryPerBuilder

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EndpointIdentity FormalTrigger)
open Anechoic.Programmatic.RuntimeHashDiscovery (ReadHashes)
open Anechoic.Programmatic.RuntimeHashDiscovery.PerBuilder (discover)

def endpoint_identity : EndpointIdentity := ⟨.engineRuntime, "find_pending_formal_work", some .background⟩
def endpoint_id : String := "EP15"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := RuntimeHashDiscovery.PerBuilder.access
```

## Formal Contract

```lean
def find_pending_formal_work (binding : Api.IpcBinding) :
    RuntimeEndpoint.Contract access :=
  RuntimeHashDiscovery.PerBuilder.contract binding
```

## Formal Solution

```lean
@[endpoint]
def find_pending_formal_work (state : RuntimeState) (read : ReadHashes) (trace : String)
    (scope : RuntimeScope) : RuntimeEndpoint.Reply (List FormalTrigger) :=
  discover state read trace scope
```
