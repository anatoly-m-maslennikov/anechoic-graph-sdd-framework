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
  status: archived
  version: 2
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

tool_catalog

## Purpose

Describe the tools exposed for the admitted Project.

## Formal Identity

```lean
import C206

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1

def endpoint_identity : EndpointIdentity := ⟨.apiBackend, "tool_catalog", some .end_user_request⟩
def endpoint_id : String := "EP31"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := backend_access
```

## Formal Contract

```lean
def tool_catalog : Api.HttpContract access := backend_catalog_contract
```

## Formal Solution

```lean
@[endpoint]
def tool_catalog (context : BackendContext) (target : CatalogRequest) (trace : String) : GatewayReply Catalog :=
  read_lifecycle_catalog context target trace
```
