---
atom_family: SPEC
atom_id: AN-S-5366
container:
  component: C218
tier: 2
context:
  template: endpoint_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

atom_lifecycle_create_update_atom

## Purpose

Create or edit the requested Atom revision.

## Identity

```lean
import C218

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.atomLifecycle, "atom_lifecycle_create_update_atom", .endpoint⟩
```

## Contract

```lean
def entryContract := AtomLifecycle.Contract.atom_lifecycle_create_update_atom
```

## Solution

```lean
/-
Resolve the revision and Model context before selecting the file actions.
If an edit leaves the carrier unchanged, confirm that with a readback.
For a write, apply the admitted file plan and check the persisted result
before replying.
-/

open Anechoic.Model

@[solution_function]
def atom_lifecycle_create_update_atom (entity : ModelEntity) (mode : AuthoringMode)
    (apply_and_read : AuthoringMode → CompiledEntity → List Step →
      Except FormalSpec.Api.Failure { value // conforms 32 authoredAtom value }) :
    Except FormalSpec.Api.Failure Value := do
  let schema ← (validate_model_entity entity).mapError fun diagnostic => ⟨"invalid_model_entity", diagnostic⟩
  let some entry := toolEntries.find? (fun candidate => candidate.identity == entryIdentity)
    | throw ⟨"internal_error", "The Endpoint has no registered Solution."⟩
  let saved ← apply_and_read mode schema entry.solution
  return .object [("source", saved.val)]
```
