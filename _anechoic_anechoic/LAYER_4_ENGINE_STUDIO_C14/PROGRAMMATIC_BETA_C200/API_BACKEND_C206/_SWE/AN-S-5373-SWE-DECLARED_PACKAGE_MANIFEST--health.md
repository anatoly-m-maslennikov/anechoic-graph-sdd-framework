---
atom_family: SPEC
atom_id: AN-S-5373
container:
  component: C206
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

health

## Purpose

Report Backend transport readiness through GET /health.

## Formal Identity

```lean
import C206

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1

def entryIdentity : EntryIdentity := ⟨.apiBackend, "health", .endpoint⟩
```

## Formal Contract

```lean
def entryContract : Api.HttpContract backend_access := backend_health_contract
```

## Formal Solution

```lean
@[endpoint]
def health (_request : Unit) (observed : Option Bool) (trace : String) : GatewayReply Bool :=
  read_transport_health observed trace
```
