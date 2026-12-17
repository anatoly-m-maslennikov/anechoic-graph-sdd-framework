---
atom_family: SPEC
atom_id: AN-S-5378
container:
  component: C207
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

mcp_call_tool

## Identity

```lean
import C207

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1

def entryIdentity : EntryIdentity := ⟨.mcp, "mcp_call_tool", .endpoint⟩
```

## Purpose

Forward one admitted client Tool invocation.

## Contract declaration

```lean
def entryContract : Api.McpContract mcp_access := mcp_invoke_contract
```

## Solution declaration

```lean
@[solution_function]
def mcp_call_tool (target : McpBackendTarget) (request : McpRequest) (exchange_id trace : String)
    (send : InvokeRequest → BackendObservation InvocationReply) : InvocationReply :=
  forward_invocation target request exchange_id trace send
```
