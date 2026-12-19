---
atom_family: SPEC
atom_id: AN-S-5378
container:
  component: C207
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

mcp_call_tool

## Purpose

Forward one admitted client Tool invocation.

## Formal Identity

```lean
import C207

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1

def entryIdentity : EntryIdentity := ⟨.mcp, "mcp_call_tool", .endpoint⟩
```

## Formal Contract

```lean
def entryContract : Api.McpContract mcp_access := mcp_invoke_contract
```

## Formal Solution

```lean
@[endpoint]
def mcp_call_tool (target : McpBackendTarget) (request : McpRequest) (exchange_id trace : String)
    (send : InvokeRequest → BackendObservation InvocationReply) : InvocationReply :=
  forward_invocation target request exchange_id trace send
```
