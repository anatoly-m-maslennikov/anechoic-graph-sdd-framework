---
atom_family: SPEC
atom_id: AN-S-5321
container:
  component: C204
tier: 1
context:
  template: component_declaration
  viewpoint: SWE
state:
  status: active
  version: 6
  updated_at: '2026-12-25T08:02:27Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5321@5
---

## Summary

Declare Project Structure

## Purpose

Publish the admitted Project, Component, and Endpoint identities.

## Formal Identity

```lean
import StudioComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C214"
  parent := "C204"
  name := "Project Structure"
  ordered := true
  layer := some 3
  viewpoint_whitelist := ["SWE"]
  order_number := some 2
  execution := some "In-Process"
```

## Formal Access

```lean
import C200
import Manifest
import EndpointAdmission

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .projectStructure).contract.access
```

## Formal Contract

```lean
open Anechoic.Programmatic.Endpoint



def componentAPI := activeComponentInventory .projectStructure
```
