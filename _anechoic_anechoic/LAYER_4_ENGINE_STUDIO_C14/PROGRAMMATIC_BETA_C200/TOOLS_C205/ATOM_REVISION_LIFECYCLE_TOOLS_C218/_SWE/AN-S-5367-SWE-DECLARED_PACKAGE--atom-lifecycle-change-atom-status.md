---
atom_family: SPEC
atom_id: AN-S-5367
container:
  component: C218
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: active
  version: 5
  updated_at: '2026-12-23T19:51:03Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5367@4
---

## Summary

atom_lifecycle_change_atom_status

## Purpose

Apply the admitted Model transition to the exact Atom revision in the
Project binding admitted by Backend. Select by bare Atom ID and version, not
by an alternate suffixed selector or a file path. Return only the saved
revision's Ref ID in the existing reply shape. Confirmed file settlement does
not establish that C211 staged or C217 published the new revision. If write
settlement is unknown, preserve the unknown outcome through Backend and MCP;
do not retry or infer success from later publication.

The first live Stage 1 binding admits only Decision Draft to Ready. Require
an explicit version and consistent admitted Model, authority, selected Draft,
and destination. Leave promotion to Active outside this slice; reject it
before any file effect.

## Formal Identity

```lean
import C218

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def endpoint_identity : EndpointIdentity := ⟨.atomLifecycle, "atom_lifecycle_change_atom_status", some .end_user_request⟩
def endpoint_id : String := "EP30"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := AtomLifecycle.Contract.access
```

## Formal Contract

```lean
def atom_lifecycle_change_atom_status : FormalSpec.Api.endpoint_contract access := AtomLifecycle.Contract.atom_lifecycle_change_atom_status
```

## Formal Solution

```lean
open AtomLifecycle.Solution

@[endpoint]
def atom_lifecycle_change_atom_status (ports : StatusPorts Contract.atom_lifecycle_change_atom_status.input.parameters)
    (request : Contract.atom_lifecycle_change_atom_status.input.parameters) : Contract.atom_lifecycle_change_atom_status.output := settle do
  let basis ← (ports.read_basis request).mapError Subtype.val
  let move ← validate_status_request request.val basis
  let some entry := toolEntries.find? (fun candidate => candidate.identity == endpoint_identity.key)
    | throw missing_status_solution
  let candidate ← (ports.plan_destination request basis move).mapError Subtype.val
  let destination ← (validate_status_destination basis move candidate).mapError invalid_move
  let saved ← ports.apply_and_read basis move candidate destination entry.solution
  return settle_saved_status move ⟨destination.atom_id, destination.version⟩ saved
```
