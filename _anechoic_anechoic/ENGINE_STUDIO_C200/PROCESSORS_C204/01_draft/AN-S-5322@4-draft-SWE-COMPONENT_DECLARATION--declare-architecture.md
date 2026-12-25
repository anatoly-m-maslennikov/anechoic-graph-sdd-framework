---
atom_family: SPEC
atom_id: AN-S-5322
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
  - AN-S-5322@3
  - AN-S-5322@2
---

## Summary

Declare Architecture

## Purpose

Publish the checked Formal Spec against the committed Model and Structure.
C215 exclusively owns creation, alteration, and row writes for
`canon.mrt_formal_spec`, `canon.ops_formal_spec_applied`,
`canon.ops_formal_spec_attempts`, and `canon.ops_formal_spec_compile_issues`.

**Bootstrap mode (local).** Compile the explicitly selected local declarations
against matching local Model, Template, and Structure artifacts. Return local
Formal Spec artifacts and diagnostics without opening the Project database or
writing any Canon table.

**Regular mode (database).** Read admitted declarations and the exact committed
Model, Template, and Structure bases from the Project database. Schema Setup
executes C215's declared DDL only under C215's issued grant. Formal Spec output
and applied hashes commit together under C215's writer. Record only the
Formal Access, Contract and Solution hashes routed to C215 by EP15. The
Identity and Formal Endpoints sections remain checked inputs where needed;
only C214 records their applied hashes. Upstream publications are read-only.
Other builders and Runtime cannot write C215's output, attempt, or
compile-issue tables.

C215 owns read-only views of published checked Endpoint contracts,
declared imports and declared peer calls, tied to the Model and Structure
bases of the checked publication. Include the compiler-checked imports and
peer access in C215's own published output in the same transaction as the
checked contract and applied hashes. The existing list of referenced calls
is not a peer-access declaration. Export `declared_imports` and
`declared_peer_access` from the elaborated Endpoint `Access` value itself,
including declarations unused by the Contract's call list. Preserve each
import's kind and mode or module name, and each peer target's owner and
Endpoint name. These fields record checked declarations, not proof of
provider admission for an individual use. Do not infer permissions from
source sites or create runtime call or write authority from a view.

Select the mode explicitly. Use the same Formal Spec compiler in both modes.

The first joined database MVP checks one Endpoint's retained Formal Spec
against the committed Model and Structure, then publishes the checked Spec
and applied input hashes together. Stop on failure; do not write attempt or
compile-issue records, retry, recover, or fall back to local inputs.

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

## Formal Access

```lean
import C200
import Manifest
import EndpointAdmission
import CanonExecutionMode

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .architecture).contract.access
```

## Formal Contract

```lean
open Anechoic.Programmatic.Endpoint

def modeWrites (mode : CanonExecutionMode.Mode) : List String := CanonExecutionMode.dbWrites mode .formalSpec

def ownedCanonicalTables : List String := modeWrites .regularDatabase



def admits_owned_write (table : String) : Bool := ownedCanonicalTables.contains table

def componentAPI := activeComponentInventory .architecture
```
