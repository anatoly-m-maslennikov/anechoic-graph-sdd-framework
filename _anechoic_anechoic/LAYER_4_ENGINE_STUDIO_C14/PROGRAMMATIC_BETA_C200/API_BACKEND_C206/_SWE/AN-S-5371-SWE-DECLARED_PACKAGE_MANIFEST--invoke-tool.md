---
atom_family: SPEC
atom_id: AN-S-5371
container:
  component: C206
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

invoke_tool

## Purpose

Dispatch a registered Tool and return the owner's outcome.

## Formal Identity

```lean
import C206

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1

def entryIdentity : EntryIdentity := ⟨.apiBackend, "invoke_tool", .endpoint⟩
```

## Formal Contract

```lean
def entryContract : Api.HttpContract backend_access := backend_invoke_contract
```

## Formal Solution

```lean
@[endpoint]
def invoke_tool (context : BackendContext) (input : InvokeRequest) (delegation : EndpointGrant)
    (dispatch : SelectedTool → OwnerObservation) (trace : String) : InvocationReply :=
  invoke_lifecycle_owner context input delegation dispatch trace
```
