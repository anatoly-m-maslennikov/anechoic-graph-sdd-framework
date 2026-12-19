---
atom_family: SPEC
atom_id: AN-S-5367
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

atom_lifecycle_change_atom_status

## Purpose

Apply the admitted Model transition to the Atom revision. Return the Ref ID
of the saved revision.

## Formal Identity

```lean
import C218

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.atomLifecycle, "atom_lifecycle_change_atom_status", .endpoint⟩
```

## Formal Contract

```lean
def entryContract := AtomLifecycle.Contract.atom_lifecycle_change_atom_status
```

## Formal Solution

```lean
open AtomLifecycle.Solution

@[endpoint]
def atom_lifecycle_change_atom_status (ports : StatusPorts entryContract.input.parameters)
    (request : entryContract.input.parameters) : entryContract.output := settle do
  let basis ← (ports.read_basis request).mapError Subtype.val
  let move ← validate_status_request request.val basis
  let some entry := toolEntries.find? (fun candidate => candidate.identity == entryIdentity)
    | throw missing_status_solution
  let saved ← ports.apply_and_read request move entry.solution
  return status_reply saved
```
