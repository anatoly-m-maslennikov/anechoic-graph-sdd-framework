---
atom_family: SPEC
atom_id: AN-S-5370
container:
  component: C206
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
  - AN-S-5370@2
---

## Summary

tool_catalog

## Purpose

Require the exact authenticated Ready Project and return the complete Beta
Local Release catalog for that Project. Use the same admitted tool frontier
as invocation. A missing route is an explicit failure, not an empty success
or a reason to serve Current. Reading the catalog has no write effect.

## Formal Identity

```lean
import C206

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1 Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

def endpoint_identity : EndpointIdentity := ⟨.apiBackend, "tool_catalog", some .end_user_request⟩
def endpoint_id : String := "EP31"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := releaseBackendAccess
```

## Formal Contract

```lean
def tool_catalog : Api.HttpContract access := releaseCatalog
```

## Formal Solution

```lean
@[endpoint]
def tool_catalog (context : BackendContext) (target : CatalogRequest) (trace : String) : GatewayReply Catalog :=
  readCatalog context target trace
```
