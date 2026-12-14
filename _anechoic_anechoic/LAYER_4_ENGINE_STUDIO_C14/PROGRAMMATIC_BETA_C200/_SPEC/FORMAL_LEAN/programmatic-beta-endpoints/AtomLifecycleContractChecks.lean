import AtomLifecycleContract

open FormalSpec
open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

namespace AtomLifecycle.Contract

private def create := endpointContract Anechoic.Programmatic.Endpoint.atom_lifecycle_create_update_atom
private def change := endpointContract Anechoic.Programmatic.Endpoint.atom_lifecycle_change_atom_status

example : atom_lifecycle_create_update_atom.input.parameters =
    { value // acceptsRequest create value } := rfl
example : atom_lifecycle_create_update_atom.output =
    { reply // accepts_lifecycle_reply create (.record [("source", authoredAtom)] []) reply } := rfl
example : atom_lifecycle_change_atom_status.input.parameters =
    { value // acceptsRequest change value } := rfl
example : atom_lifecycle_change_atom_status.output =
    { reply // accepts_lifecycle_reply change .nullValue reply } := rfl

#guard accepts_lifecycle_reply change .nullValue (.succeeded .nullValue)
#guard !(accepts_lifecycle_reply change .nullValue (.succeeded (.object [("effects", .array [])])))
#guard (witness 32 authoredAtom).any (fun atom =>
  let result := Shape.record [("source", authoredAtom)] []
  accepts_lifecycle_reply create result (.succeeded (.object [("source", atom)])) &&
    !(accepts_lifecycle_reply create result (.succeeded (.object [
      ("source", atom), ("receipt", .object [])]))))
#guard accepts_lifecycle_reply change .nullValue (.partiallySucceeded none ⟨.io, "write_failed", "Write failed"⟩)
#guard accepts_lifecycle_reply change .nullValue (.unknown ⟨.outcomeUnknown, "unknown", "Outcome unknown"⟩)

#guard atom_lifecycle_create_update_atom.input.endpoint == create.name
#guard atom_lifecycle_change_atom_status.input.endpoint == change.name
#guard atom_lifecycle_create_update_atom.valid && atom_lifecycle_change_atom_status.valid
#guard components.all (fun component =>
  let key := displayName component
  atom_lifecycle_create_update_atom.caller.permits (.component key) == create.callers.contains (.component component) &&
  atom_lifecycle_change_atom_status.caller.permits (.component key) == change.callers.contains (.component component))
#guard create.callers == [Principal.component .apiBackend] &&
  change.callers == [Principal.component .apiBackend]
#guard !atom_lifecycle_create_update_atom.caller.permits (.external "operator") &&
  !atom_lifecycle_change_atom_status.caller.permits (.external "operator")
#guard [Access.dbRead, .fileRead, .fileCreate, .fileEdit, .fileMove].all (permitsCaller .atomLifecycle)

end AtomLifecycle.Contract
