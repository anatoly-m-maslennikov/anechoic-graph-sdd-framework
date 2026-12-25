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
  status: active
  version: 6
  updated_at: '2026-12-24T20:02:59Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5366@5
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

Apply the existing Endpoint operation and selector contract. Resolve the Atom
family, Role, Template, inherited sections, Properties, Relations, initial
status, editability, and revision constraints from the admitted effective
Model. Resolve owner and placement using the applicable Model rules and the
matching committed Structure, not a hard-coded directory or Template name.
The caller cannot choose a validator or bypass a formal check. Do not keep
family, Template, Role, layout, or status allowlists in the tool or transport.
Only the published Endpoint name, wire shape, explicit operation selector
and correlation rules are fixed at this boundary.

For Beta Local Release, the existing authoring tool also admits creating a new
revision and creating a copy after the exact source revision has been resolved
from the selected Project's committed publication. A revision preserves Atom
identity and uses the Model-admitted next revision. A copy uses a new Atom
identity and its Model-admitted initial revision. Validate each operation's
complete proposed population and effect set, including the exact intended
create destination. The Beta Local Release happy path for either operation
creates one Draft and leaves the committed source unchanged. If the admitted
Model requires additional effects, refuse this path before dispatch rather
than carrying out a partial plan. Recheck source and destination before
dispatch. Use the existing `atom_id`,
`copy` and `edit` selectors and the `source` reply, not a new public tool name.
Release verification must distinguish admitted revision and copy behavior from
acceptance of the shared JSON input shape. The candidate checks in
`ReleaseAuthoringPlanChecks.lean` cover allocation across every status (including
archived revisions), a fresh copy ID, refusal of additional effects, and
owner recheck of the exact source bytes, publication and absent destination.
They do not replace Model/entity or post-effect read-back validation.

Apply `Use Declared Model` for preflight and the owner-boundary
recheck before any file effect. Check the exact source revision and any
required update marker before applying an edit. Validate the proposed resulting carrier and applicable population on
the same Model and retained publication: include the planned new or edited
revision and enforce the Model's required instance, formal, and population
constraints. Preserve source text and confirm only the planned authorized file
effects. If the applicable rule, basis, population, placement or authority
cannot be established, return an explicit error before mutation; do not guess,
fall back or silently skip a check. Unknown file settlement is not retried.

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
    (derived : Release.DerivedPorts Contract.atom_lifecycle_create_update_atom.input.parameters)
    (request : Contract.atom_lifecycle_create_update_atom.input.parameters) : Contract.atom_lifecycle_create_update_atom.output := settle do
  let basis ← (ports.read_basis request).mapError Subtype.val
  unless admits_authoring_basis request.val basis.mode basis.selected do throw invalid_authoring_basis
  let schema ← (validate_model_entity basis.entity).mapError invalid_model
  match basis.mode with
  | .revise _ | .copy _ =>
    let (destination, saved) ← Release.deriveAndSave derived request basis schema
    return source_reply destination saved
  | .create | .edit _ =>
    let some entry := toolEntries.find? (fun candidate => candidate.identity == endpoint_identity.key)
      | throw missing_authoring_solution
    let destination ← (ports.plan_destination request basis schema).mapError Subtype.val
    unless matches_authoring_entity schema destination.revision &&
        admits_authoring_destination basis.mode basis.selected destination.revision do
      throw (invalid_model "The selected operation does not admit this destination revision.")
    let saved ← ports.apply_and_read request basis.mode schema destination entry.solution
    return source_reply destination saved
```
