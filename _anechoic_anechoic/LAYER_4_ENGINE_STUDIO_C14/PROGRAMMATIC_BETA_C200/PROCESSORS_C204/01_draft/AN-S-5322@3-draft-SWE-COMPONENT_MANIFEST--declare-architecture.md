---
atom_family: SPEC
atom_id: AN-S-5322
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
  - AN-S-5322@2
---

## Summary

Declare Architecture

## Purpose

Publish the checked Formal Spec against the committed Model and Structure.
C215 exclusively owns creation, alteration, and row writes for
`canon.mrt_formal_spec`, `canon.ops_formal_spec_applied`,
`canon.ops_formal_spec_attempts`, and `canon.ops_formal_spec_compile_issues`.

Schema Setup executes C215's declared DDL only under C215's issued grant.
The Formal Spec output and applied hashes commit together. The Model,
resolved Templates, and Structure are read-only inputs. Other builders and
Runtime cannot write C215's output, attempt, or compile-issue tables.

## Formal Identity

```lean
import BetaComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C215"
  parent := "C204"
  name := "Architecture"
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
  ["canon.mrt_formal_spec", "canon.ops_formal_spec_applied",
   "canon.ops_formal_spec_attempts", "canon.ops_formal_spec_compile_issues"]

def access := (Anechoic.Programmatic.manifest .architecture).contract.access

def admits_owned_write (table : String) : Bool := ownedCanonicalTables.contains table

def componentAPI := activeComponentInventory .architecture
```
