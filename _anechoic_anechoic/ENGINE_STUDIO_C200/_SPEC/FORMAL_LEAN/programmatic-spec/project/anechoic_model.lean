import anechoic_model
import project.compiled_model
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_declaration_atom_status_instance_constraint_declaration

namespace Anechoic.Programmatic.Model

open Anechoic.Programmatic.Endpoint.AtomPolicy

/-- Select Current carriers for the existing authoring endpoints. Ready Spec and
    Config revisions can be selected for promotion. Legacy active Tickets map
    to the Ontology's open work status. -/
def current_selection_admits (revision : Revision) : Bool :=
  match revision.kind with
  | .asset => false
  | .atom .ticket =>
    let status := if revision.status == "active" then "in_work" else revision.status
    Anechoic.Model.atom_status_in_group .ticket status .open
  | .atom family =>
    Anechoic.Model.atom_status_in_group family revision.status .current ||
      Anechoic.Model.atom_status_in_group family revision.status .ready_for_activation

def spec_atom_ids_unique_by_status (revisions : List Revision) : Bool :=
  let keys := (revisions.filter fun revision =>
    revision.kind == .atom .spec && current_selection_admits revision).map fun revision =>
      (revision.ref.atomId, revision.status)
  keys.eraseDups.length == keys.length

def other_current_atom_ids_unique (revisions : List Revision) : Bool :=
  let ids := (revisions.filter fun revision =>
    revision.kind != .atom .spec && current_selection_admits revision).map (·.ref.atomId)
  ids.eraseDups.length == ids.length

def atom_revision_refs_unique (revisions : List Revision) : Bool :=
  let refs := revisions.map (·.ref)
  refs.eraseDups.length == refs.length

end Anechoic.Programmatic.Model
