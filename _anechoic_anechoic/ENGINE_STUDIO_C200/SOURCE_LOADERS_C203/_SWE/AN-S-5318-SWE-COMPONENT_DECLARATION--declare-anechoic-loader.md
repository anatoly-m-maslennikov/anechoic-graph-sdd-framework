---
atom_family: SPEC
atom_id: AN-S-5318
container:
  component: C203
tier: 1
context:
  template: component_declaration
  viewpoint: SWE
state:
  status: active
  version: 5
  updated_at: '2026-12-25T08:02:27Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5318@4
---

## Summary

Declare ANECHOIC Loader

## Purpose

Stage ANECHOIC source with schema-agnostic format parsing.

## Formal Identity

```lean
import StudioComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C211"
  parent := "C203"
  name := "ANECHOIC Loader"
  ordered := true
  layer := some 3
  viewpoint_whitelist := ["SWE"]
  order_number := some 1
  execution := some "In-Process"
```

## Formal Access

```lean
import C200
import Manifest
import EndpointAdmission

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .anechoicLoader).contract.access
```

## Formal Contract

```lean
open Anechoic.Programmatic.Endpoint



def componentAPI := activeComponentInventory .anechoicLoader
```
