---
atom_family: SPEC
atom_id: AN-S-5366
container:
  component: C218
tier: 2
context:
  template: declared_package_manifest
  viewpoint: SWE
state:
  status: active
  version: 2
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

atom_lifecycle_create_update_atom

## Purpose

Create or edit the requested Atom revision.

## Formal Identity

```lean
import C218

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.atomLifecycle, "atom_lifecycle_create_update_atom", .endpoint⟩
```

## Formal Contract

```lean
def entryContract := AtomLifecycle.Contract.atom_lifecycle_create_update_atom
```

## Formal Solution

```lean
open Anechoic.Model AtomLifecycle.Solution

@[endpoint]
def atom_lifecycle_create_update_atom (ports : AuthoringPorts entryContract.input.parameters)
    (request : entryContract.input.parameters) : entryContract.output := settle do
  let (entity, mode) ← (ports.read_basis request).mapError Subtype.val
  let schema ← (validate_model_entity entity).mapError invalid_model
  let some entry := toolEntries.find? (fun candidate => candidate.identity == entryIdentity)
    | throw missing_authoring_solution
  let saved ← ports.apply_and_read request mode schema entry.solution
  return source_reply saved
```
