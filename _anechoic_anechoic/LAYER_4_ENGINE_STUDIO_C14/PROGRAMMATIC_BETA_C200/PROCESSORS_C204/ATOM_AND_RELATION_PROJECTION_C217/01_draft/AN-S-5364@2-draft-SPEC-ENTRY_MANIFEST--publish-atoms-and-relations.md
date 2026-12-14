---
atom_family: SPEC
atom_id: AN-S-5364
container:
  component: C217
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

publish_atoms_and_relations

## Identity

```lean
import EndpointAdmission
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.atomProjection, "publish_atoms_and_relations", .endpoint⟩
```

## Purpose

Validate staged Atoms against the applicable Model. Publish one row per
Atom revision in `atom_processor.mrt_atoms`, including its relations and
derived fields.

## Contract declaration

```lean
def entryContract : Contract := endpointContract publish_atoms_and_relations
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  ((admittedComponentInventory .atomProjection).direct.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
