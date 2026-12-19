---
atom_family: SPEC
atom_id: AN-S-5377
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

mcp_list_tools

## Purpose

Present the Backend tools that MCP can expose.

## Formal Identity

```lean
import C207

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1

def entryIdentity : EntryIdentity := ⟨.mcp, "mcp_list_tools", .endpoint⟩
```

## Formal Contract

```lean
def entryContract : Api.McpContract mcp_access := mcp_catalog_contract
```

## Formal Solution

```lean
@[endpoint]
def mcp_list_tools (target : McpBackendTarget) (context : McpContext) (exchange_id trace : String)
    (read : CatalogRequest → BackendObservation (GatewayReply Catalog)) :
    GatewayReply (List FormalToolDescriptor) :=
  forward_catalog target context exchange_id trace read
```
