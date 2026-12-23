---
atom_family: SPEC
atom_id: AN-S-5321
container:
  component: C204
tier: 1
context:
  template: component_manifest
  viewpoint: SWE
state:
  status: draft
  version: 3
  updated_at: '2026-12-23T03:48:32Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5321@2
---

## Summary

Declare Project Structure

## Purpose

Publish the admitted Project, Component, and Endpoint identities.
C214 exclusively owns creation, alteration, and row writes for
`canon.mrt_project`, `canon.mrt_components`, `canon.mrt_endpoints`,
`canon.ops_structure_applied`, `canon.ops_structure_attempts`, and
`canon.ops_structure_compile_issues`.

Schema Setup executes C214's declared DDL only under C214's issued grant.
The Structure output and applied hashes commit together. The Model and
resolved Templates are read-only inputs. Other builders and Runtime cannot
write C214's output or own attempt and compile-issue tables.

## Formal Identity

```lean
import BetaComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C214"
  parent := "C204"
  name := "Project Structure"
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

def ownedCanonicalTables : List String :=
  ["canon.mrt_project", "canon.mrt_components", "canon.mrt_endpoints",
   "canon.ops_structure_applied", "canon.ops_structure_attempts", "canon.ops_structure_compile_issues"]

def access := (Anechoic.Programmatic.manifest .projectStructure).contract.access

def admits_owned_write (table : String) : Bool := ownedCanonicalTables.contains table

def componentAPI := activeComponentInventory .projectStructure
```
