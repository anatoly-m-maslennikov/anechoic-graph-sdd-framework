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
  status: draft
  version: 4
  updated_at: '2026-12-23T11:00:06Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5321@3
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

**Bootstrap mode (local).** Compile explicitly selected local declarations
against the matching local Model and resolved Template artifacts. Return local
Structure artifacts and diagnostics without opening the Project database or
writing any Canon table.

**Regular mode (database).** Read the admitted declarations and the exact
committed Model and Template basis from the Project database. Schema Setup
executes C214's declared DDL only under C214's issued grant. Structure output
and applied hashes commit together under C214's writer. Model and resolved
Templates are read-only inputs. Other builders and Runtime cannot write
C214's output, attempt, or compile-issue tables.

C214 owns read-only views for committed Component ancestry, declared
source placement and Endpoint ownership. Include both Model and Structure
bases on each row. Source placement is the checked Structure mapping, not
an independently rediscovered filesystem inventory or a write grant. A
consumer requiring current Structure must compare both committed bases.

Select the mode explicitly. Use the same Structure compiler in both modes.

The first joined database MVP demonstrates one successful build on a fresh
Project DB: read the committed inputs, compile, and publish Structure and
its applied hashes together. Stop the run on any failure. It does not write
attempt or compile-issue records, recover a prior run, retry, or switch to
local inputs. Owner and input-basis checks still apply.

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

## Formal Access

```lean
import C200
import Manifest
import EndpointAdmission
import CanonExecutionMode

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .projectStructure).contract.access
```

## Formal Contract

```lean
open Anechoic.Programmatic.Endpoint

def modeWrites (mode : CanonExecutionMode.Mode) : List String := CanonExecutionMode.dbWrites mode .structure

def ownedCanonicalTables : List String := modeWrites .regularDatabase



def admits_owned_write (table : String) : Bool := ownedCanonicalTables.contains table

def componentAPI := activeComponentInventory .projectStructure
```
