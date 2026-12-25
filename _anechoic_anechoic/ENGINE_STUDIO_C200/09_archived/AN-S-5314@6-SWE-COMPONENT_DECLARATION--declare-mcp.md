---
atom_family: SPEC
atom_id: AN-S-5314
container:
  component: C200
tier: 1
context:
  template: component_declaration
  viewpoint: SWE
state:
  status: archived
  version: 6
  updated_at: '2026-12-25T01:56:09Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5314@5
---

## Summary

Declare MCP

## Purpose

Give agents access to the Studio's admitted tools through MCP. Completing a
request or closing a session does not stop this resident request process.
The Beta Local Release tool frontier is exactly the two existing C218
lifecycle tools and C221's `query_run`, selected and forwarded through C206.
MCP's calls and imports do not widen. C206 forwards inline queries and
only delegates lifecycle file effects; MCP must not call C221 or C218 directly.
The Console remains outside this release.

## Formal Identity

```lean
import BetaComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C207"
  parent := "C200"
  name := "MCP"
  ordered := true
  layer := some 2
  viewpoint_whitelist := ["SWE"]
  order_number := some 7
  execution := some "Process"
```

## Formal Access

```lean
import C207

open FormalSpec Anechoic.Programmatic.Endpoint.Stage1

def access : Api.Access := mcp_access
```

## Formal Contract

```lean
open FormalSpec Anechoic.Programmatic.Endpoint.Stage1 Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

def process_lifecycle_role : String := "resident_request"

def releaseEndpoints (binding : Api.IpcBinding) : List (Api.ApcContract access) :=
  [releaseMcpCatalog.toApcContract, releaseMcpInvoke.toApcContract, (mcp_health_contract binding).toApcContract]
```
