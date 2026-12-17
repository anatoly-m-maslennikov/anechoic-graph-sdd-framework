---
atom_family: SPEC
atom_id: AN-S-5419
container:
  component: C207
tier: 2
context:
  template: endpoint_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 1
  updated_at: '2026-12-05T15:38:27.321842+00:00'
---

## Summary

health

## Purpose

Report MCP transport readiness to Engine Runtime.

## Identity

```lean
import C207

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1

def entryIdentity : EntryIdentity := ⟨.mcp, "health", .endpoint⟩
```

## Contract

```lean
def entryContract (binding : Api.IpcBinding) : Api.IpcContract mcp_access := mcp_health_contract binding
```

## Solution

```lean
/-
Startup

Engine Runtime launches MCP after API Backend is ready. MCP uses Backend HTTP
for Tool calls and reports its own readiness through the private `health` Endpoint.
-/

@[solution_function]
def health (_request : Unit) (observed : Option Bool) (trace : String) : GatewayReply Bool :=
  read_transport_health observed trace
```
