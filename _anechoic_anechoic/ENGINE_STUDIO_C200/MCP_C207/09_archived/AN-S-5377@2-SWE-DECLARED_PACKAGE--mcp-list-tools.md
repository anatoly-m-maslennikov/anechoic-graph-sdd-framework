---
atom_family: SPEC
atom_id: AN-S-5377
container:
  component: C207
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

mcp_list_tools

## Purpose

Present the Backend tools that MCP can expose.

## Formal Identity

```lean
import C207

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1

def endpoint_identity : EndpointIdentity := ⟨.mcp, "mcp_list_tools", some .end_user_request⟩
def endpoint_id : String := "EP34"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := mcp_access
```

## Formal Contract

```lean
def mcp_list_tools : Api.McpContract access := mcp_catalog_contract
```

## Formal Solution

```lean
@[endpoint]
def mcp_list_tools (target : McpBackendTarget) (context : McpContext) (exchange_id trace : String)
    (read : CatalogRequest → BackendObservation (GatewayReply Catalog)) :
    GatewayReply (List FormalToolDescriptor) :=
  forward_catalog target context exchange_id trace read
```
