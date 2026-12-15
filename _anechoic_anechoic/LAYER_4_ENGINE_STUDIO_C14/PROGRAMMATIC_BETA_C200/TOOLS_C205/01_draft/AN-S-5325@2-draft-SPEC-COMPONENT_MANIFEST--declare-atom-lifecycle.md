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

Declare Atom Lifecycle

## Purpose

Apply an admitted Atom lifecycle change to its files.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C218',
    layer=3,
    name='Atom Lifecycle',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Contract

Create or Update returns the resulting Atom. Change Status acknowledges
the requested status change. The caller receives an explicit error
on refusal, failure, partial success, or unknown outcome. File operations
and their receipts are internal to the Tool.

```lean
import EndpointAdmission
import EndpointContracts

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
    caller := .only (spec.callers.filterMap fun
      | .component component => some (.component (displayName component))
      | _ => none) }

def atom_lifecycle_change_atom_status : ApcContract access :=
  let spec := endpointContract Anechoic.Programmatic.Endpoint.atom_lifecycle_change_atom_status
  { input := .call spec.name { value // acceptsRequest spec value }
    output := { reply // accepts_lifecycle_reply spec .nullValue reply }
    typed_errors := typed_lifecycle_errors ⟨⟨.internalError, "internal_error", "trace"⟩, by native_decide⟩
    side_effects := .from_access (.file .rw)
    caller := .only (spec.callers.filterMap fun
      | .component component => some (.component (displayName component))
      | _ => none) }

end AtomLifecycle.Contract
```

## Solution

```lean
import Manifest

open Anechoic.Programmatic

def componentSolution := (manifest .atomLifecycle).solution
```

### Startup

Backend dispatches the admitted Create Update Atom or Change Atom Status Endpoint.
A one-shot worker uses that request and returns the Tool outcome to its caller.

## Exact Spec references

- [AN-S-5366@2-draft](../ATOM_LIFECYCLE_C218/01_draft/AN-S-5366@2-draft-SPEC-ENTRY_MANIFEST--atom-lifecycle-create-update-atom.md) · atom_lifecycle_create_update_atom
- [AN-S-5367@2-draft](../ATOM_LIFECYCLE_C218/01_draft/AN-S-5367@2-draft-SPEC-ENTRY_MANIFEST--atom-lifecycle-change-atom-status.md) · atom_lifecycle_change_atom_status
