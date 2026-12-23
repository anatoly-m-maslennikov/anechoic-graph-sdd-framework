---
atom_family: SPEC
atom_id: AN-S-5318
container:
  component: C203
tier: 1
context:
  template: component_manifest
  viewpoint: SWE
state:
  status: archived
  version: 2
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

Declare ANECHOIC Loader

## Purpose

Stage ANECHOIC source with schema-agnostic format parsing.

## Formal Identity

```lean
import BetaComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C211"
  parent := "C203"
  name := "ANECHOIC Loader"
  ordered := true
  layer := some 3
  viewpoint_whitelist := ["SWE"]
```

## Formal Contract

```lean
import C200
import Manifest
import EndpointAdmission

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .anechoicLoader).contract.access

def componentAPI := activeComponentInventory .anechoicLoader
```
