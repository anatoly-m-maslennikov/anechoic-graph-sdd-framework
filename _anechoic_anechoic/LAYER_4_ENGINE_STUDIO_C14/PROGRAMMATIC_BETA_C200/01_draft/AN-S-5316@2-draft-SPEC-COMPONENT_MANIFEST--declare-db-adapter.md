---
atom_family: SPEC
atom_id: AN-S-5316
container:
  component: C200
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

Declare DB Adapter

## Purpose

Apply scoped RO and RW database grants.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C209',
    layer=2,
    name='DB Adapter',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Boundaries

```python
{}
```

## Formal Boundaries

```lean
import Manifest

open Anechoic.Programmatic

def componentBoundaries := (manifest .dbAdapter).allow
```

## Component Contract

The DB Adapter adopts [Typed Errors](AN-S-5857@1-draft-SPEC-BEHAVIOR_TRAIT--typed-errors.md)
with the shared [database failure type](../_SPEC/FORMAL_LEAN/programmatic-beta-spec/DatabaseFailure.lean).
The failure carries the database identity, qualified table name,
observed structure difference, or transaction ID as applicable.
Use a table-specific case only when the operation or database reply
identifies that table. Report a commit outcome as unknown when the
transaction was dispatched and its commit reply is missing.

```lean
import CompleteInventory
import BehaviorTraits.typed_errors

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def componentAPI := componentInventory .dbAdapter

def database_errors : FormalSpec.TypedErrors (DatabaseFailure × String) ExplicitError where
  encode := fun (cause, message) => ExplicitError.database cause message
  decode := fun error =>
    match error.fault with
    | .database cause => some (cause, error.message)
    | _ => none
  preserves_cause := fun (_, _) => rfl
```

## Solution

```lean
import Manifest

open Anechoic.Programmatic

def componentSolution := (manifest .dbAdapter).solution
```

## Exact Spec references

- [AN-S-5342@2-draft](../DB_ADAPTER_C209/01_draft/AN-S-5342@2-draft-SPEC-ENTRY_MANIFEST--open-read.md) · open_read
- [AN-S-5343@2-draft](../DB_ADAPTER_C209/01_draft/AN-S-5343@2-draft-SPEC-ENTRY_MANIFEST--open-write.md) · open_write
- [AN-S-5344@2-draft](../DB_ADAPTER_C209/01_draft/AN-S-5344@2-draft-SPEC-ENTRY_MANIFEST--read-sql.md) · read_sql
- [AN-S-5345@2-draft](../DB_ADAPTER_C209/01_draft/AN-S-5345@2-draft-SPEC-ENTRY_MANIFEST--write-sql.md) · write_sql
- [AN-S-5346@2-draft](../DB_ADAPTER_C209/01_draft/AN-S-5346@2-draft-SPEC-ENTRY_MANIFEST--provision-database.md) · provision_database
