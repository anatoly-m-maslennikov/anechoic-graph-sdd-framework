import ReplyChecks
import C213
import BehaviorTraits.use_declared_model

namespace AtomLifecycle.Solution

open FormalSpec Anechoic.Model Anechoic.RelationModel Anechoic.Programmatic.Endpoint

structure AuthoringEditBasis where
  revision : AtomRevision
  role : String
  updated_at : String

structure AuthoringBasis where
  entity : ModelEntity
  mode : AuthoringMode
  edit : Option AuthoringEditBasis := none

def admits_edit_basis (request : Value) (mode : AuthoringMode) (selected : Option AuthoringEditBasis) : Bool :=
  let editing := (workbenchField request "edit").any (conforms 1 (.literalBool true))
  match mode with
  | .edit exact =>
    editing && !(workbenchField request "copy").any (conforms 1 (.literalBool true)) &&
      selected.any fun selected =>
        let revision := selected.revision
        exact == ⟨revision.atom_id, revision.version⟩ && AtomPolicy.validVersion revision.version &&
          atom_role_family selected.role == some revision.family &&
          workbenchText request "atom_id" == some (atom_revision_ref_id revision) &&
          (workbenchText request "expected_updated_at").all (· == selected.updated_at) &&
          atom_revision_editable revision.family (selected.role == TicketAtomRole.asset.role_name) revision.status
  | _ => !editing

inductive StatusMoveFailure where
  | unresolved_model_rule
  | invalid_move

def resolve_status_move (role from_status to_status : String) :
    Except StatusMoveFailure LifecycleTransition :=
  match find_atom_revision_lifecycle role with
  | none => .error .unresolved_model_rule
  | some lifecycle =>
    match find_lifecycle_transition lifecycle from_status to_status with
    | none => .error .invalid_move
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

def matches_requested_revision (request : Value) (source : AtomRevision) : Bool :=
  workbenchText request "atom_id" == some source.atom_id &&
    match workbenchField request "version" with
    | none | some .nullValue => true
    | some (.integer version) => version == Int.ofNat source.version
    | _ => false


end AtomLifecycle.Solution
