---
atom_family: SPEC
atom_id: AN-S-5313
container:
  component: C200
tier: 1
context:
  template: component_declaration
  viewpoint: SWE
state:
  status: archived
  version: 4
  updated_at: '2026-12-23T18:44:55Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5313@3
---

## Summary

Declare API Backend

## Purpose

Expose the Studio's Project data and tools through its HTTP API.
The launched Backend adopts the resident request process trait. It remains
available between requests and does not stop when one Project becomes unavailable.

## Formal Identity

```lean
import BetaComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C206"
  parent := "C200"
  name := "API Backend"
  ordered := true
  layer := some 2
  viewpoint_whitelist := ["SWE"]
```

## Formal Access

```lean
import C200
import C206

open FormalSpec Anechoic.Programmatic.Endpoint Anechoic.Programmatic.Endpoint.Stage1

def access := (Anechoic.Programmatic.manifest .apiBackend).contract.access
```

## Formal Contract

```lean
open FormalSpec Anechoic.Programmatic.Endpoint Anechoic.Programmatic.Endpoint.Stage1



def process_lifecycle_role : String := "resident_request"

def componentAPI := activeComponentInventory .apiBackend
def stage1Endpoints : List (Api.ApcContract backend_access) :=
  [backend_catalog_contract.toApcContract, backend_invoke_contract.toApcContract,
   backend_health_contract.toApcContract]
```
