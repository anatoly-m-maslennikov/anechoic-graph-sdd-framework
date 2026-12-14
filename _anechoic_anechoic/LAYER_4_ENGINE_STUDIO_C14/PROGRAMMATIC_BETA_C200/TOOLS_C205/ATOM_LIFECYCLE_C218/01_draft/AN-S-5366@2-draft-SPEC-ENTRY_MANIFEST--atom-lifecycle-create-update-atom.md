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
import ServiceEntries
import ErrorPolicy
import AtomLifecycleContract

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

```lean
def entrySolution : Option (List Step) :=
  (toolEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
