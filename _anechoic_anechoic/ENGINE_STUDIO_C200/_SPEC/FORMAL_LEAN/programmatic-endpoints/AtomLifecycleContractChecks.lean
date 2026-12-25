import AtomLifecycleContract
import AtomLifecycleSolution

open FormalSpec
open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

namespace AtomLifecycle.Contract

private def create := endpointContract Anechoic.Programmatic.Endpoint.atom_lifecycle_create_update_atom
private def change := endpointContract Anechoic.Programmatic.Endpoint.atom_lifecycle_change_atom_status

example : atom_lifecycle_create_update_atom.input.parameters =
    { value // acceptsRequest create value } := rfl
example : atom_lifecycle_create_update_atom.output =
    { reply // acceptsReply create reply } := rfl
example : atom_lifecycle_change_atom_status.input.parameters =
    { value // acceptsRequest change value } := rfl
example : atom_lifecycle_change_atom_status.output =
    { reply // acceptsReply change reply } := rfl

#guard acceptsReply change (.succeeded (statusChangeReference ⟨"AN-S-042", 2⟩))
#guard [statusChangeReference ⟨"", 0⟩, statusChangeReference ⟨"AN-S-042", 0⟩,
    .object [("ref_id", .text "AN-S-042@02")]].all (fun payload => !acceptsReply change (.succeeded payload))
#guard !(acceptsReply change (.succeeded .nullValue))
#guard !(acceptsReply change (.succeeded (.object [("effects", .array [])])))
#guard (witness 32 authoredAtom).any (fun atom =>
  acceptsReply create (.succeeded (.object [("source", atom)])) &&
    !(acceptsReply create (.succeeded (.object [
      ("source", atom), ("receipt", .object [])]))))
#guard acceptsReply change (.partiallySucceeded none ⟨.io, "write_failed", "Write failed"⟩)
#guard acceptsReply change (.unknown ⟨.outcomeUnknown, "unknown", "Outcome unknown"⟩)

#guard atom_lifecycle_create_update_atom.input.endpoint == create.name &&
  atom_lifecycle_change_atom_status.input.endpoint == change.name
#guard atom_lifecycle_create_update_atom.valid && atom_lifecycle_change_atom_status.valid
#guard atom_lifecycle_create_update_atom.traits.map (·.name) == ["reply_correlation"] &&
  atom_lifecycle_change_atom_status.traits.map (·.name) == ["reply_correlation"]
#guard !atom_lifecycle_create_update_atom.caller.permits (.external "operator") &&
  !atom_lifecycle_change_atom_status.caller.permits (.external "operator")

end AtomLifecycle.Contract

namespace AtomLifecycle.Solution

#guard replyKind (status_reply ⟨"AN-S-100", 0⟩).val == .unknown

#guard match (status_reply ⟨"AN-S-456", 3⟩).val with
  | .succeeded payload => workbenchText payload "ref_id" == some "AN-S-456@3"
  | _ => false

#guard
  let exact : AtomPolicy.AtomRef := ⟨"AN-A-100", 2⟩
  let args := Value.object [("atom_id", .text "AN-A-100@2"), ("edit", .boolean true)]
  let selected : AuthoringEditBasis := ⟨⟨exact.atomId, exact.version, .ticket, "in_work"⟩, "Asset", "t1"⟩
  let archived := { selected with revision := { selected.revision with status := "archived" } }
  let stale := Value.object [("atom_id", .text "AN-A-100@2"), ("edit", .boolean true),
    ("expected_updated_at", .text "t0")]
  admits_edit_basis args (.edit exact) (some selected) &&
    !admits_edit_basis args (.edit exact) (some archived) &&
    !admits_edit_basis args (.edit exact) (some { selected with role := "Task" }) &&
    !admits_edit_basis args (.edit { exact with version := 3 }) (some selected) &&
    !admits_edit_basis stale (.edit exact) (some selected) &&
    !admits_edit_basis args (.edit exact) none

#guard (resolve_status_move "Task" "draft" "in_queue").isOk

#guard match resolve_status_move "Task" "done" "resolved" with
  | .error .invalid_move => true
  | _ => false

#guard match resolve_status_move "fixture_unknown_role" "draft" "in_queue" with
  | .error .unresolved_model_rule => true
  | _ => false


#guard
  let source : Anechoic.Model.AtomRevision := ⟨"AN-S-123", 3, .spec, "draft"⟩
  let select (id : String) (version : Int) : Value :=
    .object [("atom_id", .text id), ("version", .integer version)]
  matches_requested_revision (select "AN-S-123" 3) source &&
    !matches_requested_revision (select "AN-S-456" 3) source &&
    !matches_requested_revision (select "AN-S-123" 2) source

#guard
  let edge : Anechoic.Model.LifecycleTransition := ⟨"draft", "active", true⟩
  let planned : AtomPolicy.AtomRef := ⟨"AN-S-456", 3⟩
  replyKind (settle_saved_status edge planned ⟨planned, "active"⟩).val == .succeeded &&
    replyKind (settle_saved_status edge planned ⟨⟨"AN-S-123", 3⟩, "active"⟩).val == .unknown &&
    replyKind (settle_saved_status edge planned ⟨planned, "draft"⟩).val == .unknown

end AtomLifecycle.Solution
