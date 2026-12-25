---
atom_family: SPEC
atom_id: AN-S-5366
container:
  component: C218
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: archived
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

def endpoint_identity : EndpointIdentity := ⟨.atomLifecycle, "atom_lifecycle_create_update_atom", some .end_user_request⟩
def endpoint_id : String := "EP29"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := AtomLifecycle.Contract.access
```

## Formal Contract

```lean
def atom_lifecycle_create_update_atom : FormalSpec.Api.endpoint_contract access := AtomLifecycle.Contract.atom_lifecycle_create_update_atom
```

## Formal Solution

```lean
open Anechoic.Model AtomLifecycle.Solution

@[endpoint]
def atom_lifecycle_create_update_atom (ports : AuthoringPorts Contract.atom_lifecycle_create_update_atom.input.parameters)
    (request : Contract.atom_lifecycle_create_update_atom.input.parameters) : Contract.atom_lifecycle_create_update_atom.output := settle do
  let basis ← (ports.read_basis request).mapError Subtype.val
  unless admits_edit_basis request.val basis.mode basis.edit do throw invalid_edit
  let schema ← (validate_model_entity basis.entity).mapError invalid_model
  let some entry := toolEntries.find? (fun candidate => candidate.identity == endpoint_identity.key)
    | throw missing_authoring_solution
  let saved ← ports.apply_and_read request basis.mode schema entry.solution
  return source_reply saved
```
