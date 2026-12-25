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
  status: active
  version: 3
  updated_at: '2026-12-24T18:50:20Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5377@2
---

## Summary

mcp_list_tools

## Purpose

Present the exact, admitted Beta Local Release catalog for the selected
Project. Require a correlated C206 response with the two C218 lifecycle
tools and the C221 query tool. An absent or partial catalog is not a
successful tool readiness result. Do not advertise a fallback route.

## Formal Identity

```lean
import C207

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1 Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

def endpoint_identity : EndpointIdentity := ⟨.mcp, "mcp_list_tools", some .end_user_request⟩
def endpoint_id : String := "EP34"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := mcp_access
```

## Formal Contract

```lean
def mcp_list_tools : Api.McpContract access := releaseMcpCatalog
```

## Formal Solution

```lean
@[endpoint]
def mcp_list_tools (target : McpBackendTarget) (context : McpContext) (exchange_id trace : String)
    (read : CatalogRequest → BackendObservation (GatewayReply Catalog)) :
    GatewayReply (List FormalToolDescriptor) :=
  listTools target context exchange_id trace read
```
