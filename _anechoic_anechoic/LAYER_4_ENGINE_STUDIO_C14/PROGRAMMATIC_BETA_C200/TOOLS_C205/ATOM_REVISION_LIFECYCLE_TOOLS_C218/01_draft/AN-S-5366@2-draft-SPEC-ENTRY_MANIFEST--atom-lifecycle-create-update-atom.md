---
atom_family: SPEC
atom_id: AN-S-5366
container:
  component: C218
tier: 2
context:
  template: entry_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---
## Summary

atom_lifecycle_create_update_atom

## Identity

```lean
import C218

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.atomLifecycle, "atom_lifecycle_create_update_atom", .endpoint⟩
```

## Purpose

Create or edit the requested Atom revision.

## Contract declaration

```lean
def entryContract := AtomLifecycle.Contract.atom_lifecycle_create_update_atom
```

## Solution declaration

Resolve the revision and Model context before selecting the file actions.
If an edit leaves the carrier unchanged, confirm that with a readback.
For a write, apply the admitted file plan and check the persisted result
before replying.

```lean
open Anechoic.Model

@[solution_function]
def atom_lifecycle_create_update_atom (entity : ModelEntity) (mode : AuthoringMode) :
    Except FormalSpec.Api.Failure (AuthoringMode × CompiledEntity × List Step) := do
  let schema ← (validate_model_entity entity).mapError fun diagnostic => ⟨"invalid_model_entity", diagnostic⟩
  let some entry := toolEntries.find? (fun candidate => candidate.identity == entryIdentity)
    | throw ⟨"internal_error", "The Endpoint has no registered Solution."⟩
  return (mode, schema, entry.solution)
```
