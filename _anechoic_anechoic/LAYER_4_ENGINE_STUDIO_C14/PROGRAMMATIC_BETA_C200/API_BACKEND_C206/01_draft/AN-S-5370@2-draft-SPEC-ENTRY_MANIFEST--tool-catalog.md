---
atom_family: SPEC
atom_id: AN-S-5370
container:
  component: C206
tier: 2
context:
  template: entry_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---
## Summary

tool_catalog

## Identity

```lean
import C206

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1

def entryIdentity : EntryIdentity := ⟨.apiBackend, "tool_catalog", .endpoint⟩
```

## Purpose

Describe the tools exposed for the admitted Project.

## Contract declaration

```lean
def entryContract : Api.HttpContract backend_access := backend_catalog_contract
```

## Solution declaration

```lean
@[solution_function]
def tool_catalog (context : BackendContext) (target : CatalogRequest) (trace : String) : GatewayReply Catalog :=
  read_lifecycle_catalog context target trace
```
