---
atom_family: SPEC
atom_id: AN-S-5325
container:
  component: C205
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---
## Summary

Declare Atom Revision Lifecycle Tools

## Purpose

Create or update an Atom revision, or change its Status, through the
admitted Model and File Adapter.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C218',
    layer=3,
    name='Atom Revision Lifecycle Tools',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Contract

Create or Update returns the resulting Atom. Change Status acknowledges
the requested status change. The caller receives an explicit error
on refusal, failure, partial success, or unknown outcome. File operations
and their receipts are internal to the Tool.
Both Endpoints correlate the reply with the existing invocation.

```lean
import C200

open FormalSpec FormalSpec.Api
open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

namespace AtomLifecycle.Contract

def access : Api.Access where
  imports := [.db_adapter .ro, .file_adapter .ro, .file_adapter .rw]
  calls := []

def accepts_lifecycle_reply (spec : Contract) (result : Shape) (reply : Reply) : Bool :=
  (observedCase spec (replyKind reply)).any fun branch =>
    match reply with
    | .succeeded value => conforms 32 result value
    | .refused error | .failed error | .unknown error
    | .partiallySucceeded none error => validError branch error
    | .failedWithValue .. | .partiallySucceeded (some _) _ => false

def typed_lifecycle_errors {accepted : Reply → Bool}
    (sample : { error : ExplicitError // accepted (.failed error) }) :
    Api.TypedErrorOutput { reply // accepted reply } where
  Cause := { error : ExplicitError // accepted (.failed error) }
  mapping := {
    encode := fun ⟨error, admitted⟩ => ⟨.failed error, admitted⟩
    decode := fun
      | ⟨.failed error, admitted⟩ => some ⟨error, admitted⟩
      | _ => none
    preserves_cause := fun ⟨_, _⟩ => rfl }
  witness := sample

def atom_lifecycle_create_update_atom : ApcContract access :=
  let spec := endpointContract Anechoic.Programmatic.Endpoint.atom_lifecycle_create_update_atom
  { input := .call spec.name { value // acceptsRequest spec value }
    output := { reply // accepts_lifecycle_reply spec (.record [("source", authoredAtom)] []) reply }
    typed_errors := typed_lifecycle_errors ⟨⟨.internalError, "internal_error", "trace"⟩, by native_decide⟩
    side_effects := .from_access (.file .rw)
    traits := [.reply_correlation]
    caller := .only (spec.callers.filterMap fun
      | .component component => some (.component (displayName component))
      | _ => none) }

def atom_lifecycle_change_atom_status : ApcContract access :=
  let spec := endpointContract Anechoic.Programmatic.Endpoint.atom_lifecycle_change_atom_status
  { input := .call spec.name { value // acceptsRequest spec value }
    output := { reply // accepts_lifecycle_reply spec .nullValue reply }
    typed_errors := typed_lifecycle_errors ⟨⟨.internalError, "internal_error", "trace"⟩, by native_decide⟩
    side_effects := .from_access (.file .rw)
    traits := [.reply_correlation]
    caller := .only (spec.callers.filterMap fun
      | .component component => some (.component (displayName component))
      | _ => none) }

end AtomLifecycle.Contract
```

## Solution

Resolve rules from the admitted compiled Model before planning file effects.
A missing declaration produces a typed failure. File settlement uses the
existing scoped readback, exact invocation, and failure checks. A confirmed
no-op uses readback without a write.

```lean
import C200
import C213

open FormalSpec Anechoic.Programmatic

def componentSolution := (manifest .atomLifecycle).solution

namespace AtomLifecycle.Solution

open Anechoic.Model Anechoic.RelationModel

def resolve_status_move (role from_status to_status : String) :
    Except Api.Failure LifecycleTransition :=
  match find_atom_revision_lifecycle role with
  | none => .error ⟨"unresolved_model_rule", "The admitted Model has no unique lifecycle for this Role."⟩
  | some lifecycle =>
    match find_lifecycle_transition lifecycle from_status to_status with
    | none => .error ⟨"invalid_input", "The admitted Model refuses this Status move."⟩
    | some move => .ok move

theorem status_move_uses_declared_model (from_status : String) :
    uses_declared_model
      (fun lifecycle_role target => (find_atom_revision_lifecycle lifecycle_role).bind
        (fun lifecycle => find_lifecycle_transition lifecycle from_status target))
      (fun lifecycle_role target => (resolve_status_move lifecycle_role from_status target).toOption) := by
  intro lifecycle_role target
  cases source : find_atom_revision_lifecycle lifecycle_role with
  | none => simp [resolve_status_move, source, Except.toOption]
  | some lifecycle =>
    cases move : find_lifecycle_transition lifecycle from_status target <;>
      simp [resolve_status_move, source, move, Except.toOption]

end AtomLifecycle.Solution
```

### Startup

Backend dispatches the admitted Create Update Atom or Change Atom Status Endpoint.
A one-shot worker uses that request and returns the Tool outcome to its caller.

## Exact Spec references

- [AN-S-5366@2-draft](../ATOM_REVISION_LIFECYCLE_TOOLS_C218/01_draft/AN-S-5366@2-draft-SPEC-ENTRY_MANIFEST--atom-lifecycle-create-update-atom.md) · atom_lifecycle_create_update_atom
- [AN-S-5367@2-draft](../ATOM_REVISION_LIFECYCLE_TOOLS_C218/01_draft/AN-S-5367@2-draft-SPEC-ENTRY_MANIFEST--atom-lifecycle-change-atom-status.md) · atom_lifecycle_change_atom_status
