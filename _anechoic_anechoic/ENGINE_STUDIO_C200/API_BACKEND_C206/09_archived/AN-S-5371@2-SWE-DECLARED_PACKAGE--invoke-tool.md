---
atom_family: SPEC
atom_id: AN-S-5371
container:
  component: C206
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

invoke_tool

## Purpose

Dispatch a registered Tool and return the owner's outcome.

## Formal Identity

```lean
import C206

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1

def endpoint_identity : EndpointIdentity := ⟨.apiBackend, "invoke_tool", some .end_user_request⟩
def endpoint_id : String := "EP32"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := backend_access
```

## Formal Contract

```lean
def invoke_tool : Api.HttpContract access := backend_invoke_contract
```

## Formal Solution

```lean
@[endpoint]
def invoke_tool (context : BackendContext) (input : InvokeRequest) (delegation : EndpointGrant)
    (dispatch : SelectedTool → OwnerObservation) (trace : String) : InvocationReply :=
  invoke_lifecycle_owner context input delegation dispatch trace
```
