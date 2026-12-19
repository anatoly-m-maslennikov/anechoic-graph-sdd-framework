---
atom_family: SPEC
atom_id: AN-S-5319
container:
  component: C203
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

Declare Implementation Loader

## Purpose

Stage actual code with schema-aware parsing.

## Formal Identity

```lean
import BetaComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C212"
  parent := "C203"
  name := "Implementation Loader"
  viewpoint_whitelist := ["SPEC"]
  ordered := true
  layer := some 3
```

## Formal Contract

```lean
import Manifest
import EndpointAdmission

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .implementationLoader).contract.access

def componentAPI := admittedComponentInventory .implementationLoader
```
