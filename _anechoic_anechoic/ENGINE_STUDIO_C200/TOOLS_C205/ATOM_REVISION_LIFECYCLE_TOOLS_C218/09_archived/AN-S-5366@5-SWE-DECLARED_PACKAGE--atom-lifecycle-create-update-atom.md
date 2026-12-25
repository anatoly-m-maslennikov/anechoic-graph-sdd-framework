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
  version: 5
  updated_at: '2026-12-23T19:51:03Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5366@4
---

## Summary

atom_lifecycle_create_update_atom

## Purpose

Create or edit the requested Atom revision. Take the admitted Project binding
from Backend, not a caller-supplied file path or a process-wide default. Read
only that Project's committed basis. Resolve the exact owner and destination;
only C218 performs and confirms the authorized file effect. Return the existing
`source` reply with authored header text, not the Current service wrapper.
File settlement is not staging or publication settlement. After a confirmed
save, Runtime's watcher stages and publishes the change independently.

The first live Stage 1 binding admits only fresh Decision Draft creation
and edit of the exact existing Decision Draft. The edit preserves its Atom
ID, revision, and owner and requires the exact last confirmed update marker.
Do not offer copy, revise, or another template in this live slice. Decline an
unsupported input before any file effect; keep the broader typed Endpoint
Contract for later bindings.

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
  unless admits_authoring_basis request.val basis.mode basis.selected do throw invalid_authoring_basis
  let schema ← (validate_model_entity basis.entity).mapError invalid_model
  let some entry := toolEntries.find? (fun candidate => candidate.identity == endpoint_identity.key)
    | throw missing_authoring_solution
  let destination ← (ports.plan_destination request basis schema).mapError Subtype.val
  unless matches_authoring_entity schema destination.revision &&
      admits_authoring_destination basis.mode basis.selected destination.revision do
    throw (invalid_model "The selected operation does not admit this destination revision.")
  let saved ← ports.apply_and_read request basis.mode schema destination entry.solution
  return source_reply destination saved
```
