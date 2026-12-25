---
atom_family: SPEC
atom_id: AN-S-5378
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
  - AN-S-5378@2
---

## Summary

mcp_call_tool

## Purpose

Forward one admitted invocation from the Beta Local Release catalog through
C206. Preserve exact Project target, session and exchange correlation. Only lifecycle file effects are delegated. Read-only queries return inline;
MCP holds no database, storage, or file authority. Reject other
operations and do not replay a missing or uncorrelated owner reply.

## Formal Identity

```lean
import C207

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1 Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

def endpoint_identity : EndpointIdentity := ⟨.mcp, "mcp_call_tool", some .end_user_request⟩
def endpoint_id : String := "EP35"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := mcp_access
```

## Formal Contract

```lean
def mcp_call_tool : Api.McpContract access := releaseMcpInvoke
```

## Formal Solution

```lean
@[endpoint]
def mcp_call_tool (target : McpBackendTarget) (request : McpRequest) (exchange_id trace : String)
    (send : InvokeRequest → BackendObservation InvocationReply) : InvocationReply :=
  callTool target request exchange_id trace send
```
