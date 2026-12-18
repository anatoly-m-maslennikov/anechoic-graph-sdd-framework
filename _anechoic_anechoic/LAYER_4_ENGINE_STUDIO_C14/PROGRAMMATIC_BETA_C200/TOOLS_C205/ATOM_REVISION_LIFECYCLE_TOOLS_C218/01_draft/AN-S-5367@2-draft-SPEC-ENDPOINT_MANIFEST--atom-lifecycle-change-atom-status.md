---
atom_family: SPEC
atom_id: AN-S-5367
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

atom_lifecycle_change_atom_status

## Purpose

Apply the admitted Model transition to the Atom revision. Return the Ref ID
of the saved revision.

## Identity

```lean
import C218

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.atomLifecycle, "atom_lifecycle_change_atom_status", .endpoint⟩
```

## Contract

```lean
def entryContract := AtomLifecycle.Contract.atom_lifecycle_change_atom_status
```

## Solution

```lean
open Anechoic.Model Anechoic.RelationModel

@[solution_function]
def atom_lifecycle_change_atom_status (role to_status : String) (entity : ModelEntity)
    (source : AtomRevision) (before candidate : Lean.Json) (population : List LifecyclePopulationEntry)
    (validate_formal : Lean.Json → Except String Unit) (replacement_links : List (String × Nat))
    (apply_and_read : LifecycleTransition → List Step → Except FormalSpec.Api.Failure AtomPolicy.AtomRef) :
    Except FormalSpec.Api.Failure Value := do
  let move ← AtomLifecycle.Solution.resolve_status_move role source.status to_status
  (validate_lifecycle_transition move entity candidate before source population validate_formal replacement_links)
    |>.mapError (fun diagnostic => ⟨"invalid_input", diagnostic⟩)
  let some entry := toolEntries.find? (fun candidate => candidate.identity == entryIdentity)
    | throw ⟨"internal_error", "The Endpoint has no registered Solution."⟩
  let saved ← apply_and_read move entry.solution
  return statusChangeReference saved
```
