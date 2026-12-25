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
  status: draft
  version: 6
  updated_at: '2026-12-24T08:58:42Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5367@5
---

## Summary

atom_lifecycle_change_atom_status

## Purpose

Apply the admitted Model transition to the exact Atom revision in the
Project binding admitted by Backend. Use the published selector contract:
a bare Atom ID and any explicit version, never a suffixed selector or file
path. Resolve exactly one source revision under the selected Project's
committed basis. Return only the saved revision's Ref ID in the existing
reply shape. Confirmed file settlement does not establish that C211 staged
or C217 published the revision. Unknown settlement stays unknown through
Backend and MCP; do not retry or infer success from later publication.

Resolve the source family, Role and Template and the requested lifecycle
edge from the applicable Model. Do not enumerate allowed status values or
transition pairs in C218, Backend, or MCP. The Model determines which edge
is legal, which authored fields are preserved, whether to validate the
revision and its formal sections, and whether to rekey or archive replaced
revisions. Admit all declared transitions on all supported effective Model
Templates; an unresolved rule is an explicit error, not permission to use
a different Model or skip validation.

Apply `Use Declared Model` (`AN-S-5860@2`) for preflight and the owner-boundary
recheck before any file effect. Build the transition plan from the exact
source, checked destination and
applicable committed population, including any required replacement links,
Current/Version uniqueness, family and Role consistency, and Summary
consistency. Validate the resulting population and every planned file effect
before dispatching mutation. Enforce the admitted file authority on each
effect; a read projection cannot grant write or promotion authority. Preserve
the planned effect evidence and the exact outcome. Do not report Ready or
publication from the file reply.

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
