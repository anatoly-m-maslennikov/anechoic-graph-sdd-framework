---
atom_family: SPEC
atom_id: AN-S-5310
container:
  component: C200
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

Declare Source Loaders

## Purpose

Keep staging current with changes to the Project's source files.

## Formal Identity

```lean
import BetaComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C203"
  parent := "C200"
  name := "Source Loaders"
  ordered := true
  layer := some 2
  viewpoint_whitelist := ["SWE"]
```

## Formal Contract

```lean
import C200
import Manifest
import CompleteInventory

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .sourceLoaders).contract.access

def componentAPI := activeComponentInventory .sourceLoaders
```
