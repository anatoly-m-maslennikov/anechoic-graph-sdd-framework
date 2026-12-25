---
atom_family: SPEC
atom_id: AN-S-5373
container:
  component: C206
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: active
  version: 2
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

health

## Purpose

Report Backend transport readiness through GET /health.

## Formal Identity

```lean
import C206

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1

def endpoint_identity : EndpointIdentity := ⟨.apiBackend, "health", some .runtime_start_stop⟩
def endpoint_id : String := "EP33"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := backend_access
```

## Formal Contract

```lean
def health : Api.HttpContract access := backend_health_contract
```

## Formal Solution

```lean
@[endpoint]
def health (_request : Unit) (observed : Option Bool) (trace : String) : GatewayReply Bool :=
  read_transport_health observed trace
```
