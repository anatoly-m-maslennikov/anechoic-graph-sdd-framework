---
atom_family: SPEC
atom_id: AN-S-5419
container:
  component: C207
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: active
  version: 1
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

health

## Purpose

Report MCP transport readiness to Engine Runtime. MCP starts after the
Backend is ready and calls its HTTP tool API.

## Formal Identity

```lean
import C207

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1

def endpoint_identity : EndpointIdentity := ⟨.mcp, "health", some .runtime_start_stop⟩
def endpoint_id : String := "EP36"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := mcp_access
```

## Formal Contract

```lean
def health (binding : Api.IpcBinding) : Api.IpcContract access := mcp_health_contract binding
```

## Formal Solution

```lean
@[endpoint]
def health (_request : Unit) (observed : Option Bool) (trace : String) : GatewayReply Bool :=
  read_transport_health observed trace
```
