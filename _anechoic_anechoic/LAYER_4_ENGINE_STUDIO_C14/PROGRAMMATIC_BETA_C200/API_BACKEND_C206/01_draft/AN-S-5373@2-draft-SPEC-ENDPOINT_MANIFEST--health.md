---
atom_family: SPEC
atom_id: AN-S-5373
container:
  component: C206
tier: 2
context:
  template: endpoint_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T15:38:27.321842+00:00'
---

## Summary

health

## Purpose

Report Backend transport readiness.

## Identity

```lean
import C206

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1

def entryIdentity : EntryIdentity := ⟨.apiBackend, "health", .endpoint⟩
```

## Contract

```lean
def entryContract : Api.HttpContract backend_access := backend_health_contract
```

## Solution

```lean
/-
Startup

Engine Runtime launches API Backend after launching the ANECHOIC Loaders.
Backend serves its existing HTTP Endpoints and answers `GET /health`.
-/

@[solution_function]
def health (_request : Unit) (observed : Option Bool) (trace : String) : GatewayReply Bool :=
  read_transport_health observed trace
```
