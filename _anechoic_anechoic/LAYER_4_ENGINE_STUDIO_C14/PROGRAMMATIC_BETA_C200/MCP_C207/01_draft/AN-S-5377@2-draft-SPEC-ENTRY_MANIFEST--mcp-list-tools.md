---
atom_family: SPEC
atom_id: AN-S-5377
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

mcp_list_tools

## Identity

```lean
import C207

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1

def entryIdentity : EntryIdentity := ⟨.mcp, "mcp_list_tools", .endpoint⟩
```

## Purpose

Present the Backend tools that MCP can expose.

## Contract declaration

```lean
def entryContract : Api.McpContract mcp_access := mcp_catalog_contract
```

## Solution declaration

```lean
@[solution_function]
def mcp_list_tools (target : McpBackendTarget) (context : McpContext) (exchange_id trace : String)
    (read : CatalogRequest → BackendObservation (GatewayReply Catalog)) :
    GatewayReply (List FormalToolDescriptor) :=
  forward_catalog target context exchange_id trace read
```
