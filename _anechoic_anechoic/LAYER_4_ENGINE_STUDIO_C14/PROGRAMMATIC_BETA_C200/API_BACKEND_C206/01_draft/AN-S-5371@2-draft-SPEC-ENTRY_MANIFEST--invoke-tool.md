---
atom_family: SPEC
atom_id: AN-S-5371
container:
  component: C206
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

invoke_tool

## Identity

```lean
import C206

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1

def entryIdentity : EntryIdentity := ⟨.apiBackend, "invoke_tool", .endpoint⟩
```

## Purpose

Dispatch a registered Tool and return the owner's outcome.

## Contract declaration

```lean
def entryContract : Api.HttpContract backend_access := backend_invoke_contract
```

## Solution declaration

```lean
@[solution_function]
def invoke_tool (context : BackendContext) (input : InvokeRequest) (delegation : EndpointGrant)
    (dispatch : SelectedTool → OwnerObservation) (trace : String) : InvocationReply :=
  invoke_lifecycle_owner context input delegation dispatch trace
```
