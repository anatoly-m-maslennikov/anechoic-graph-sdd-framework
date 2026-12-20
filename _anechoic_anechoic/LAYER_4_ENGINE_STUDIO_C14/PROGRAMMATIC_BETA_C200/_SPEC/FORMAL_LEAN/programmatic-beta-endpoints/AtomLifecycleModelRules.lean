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
  selected : Option AuthoringEditBasis := none

def revision_role (revision : AtomRevision) : Option String :=
  atom_role_names.find? fun role =>
    atom_role_family role == some revision.family &&
      (revision.atom_id.splitOn "-")[1]? == some (role_midfix role)

def matches_authoring_entity (schema : CompiledEntity) (revision : AtomRevision) : Bool :=
  schema.family == revision.family && (revision_role revision).any fun role =>
    schema.family == .project_config || role == atom_role schema.family schema.kind

def admits_edit_basis (request : Value) (mode : AuthoringMode) (selected : Option AuthoringEditBasis) : Bool :=
  let editing := (workbenchField request "edit").any (conforms 1 (.literalBool true))
  match mode with
  | .edit exact =>
    editing && !(workbenchField request "copy").any (conforms 1 (.literalBool true)) &&
      selected.any fun selected =>
        let revision := selected.revision
        exact == ⟨revision.atom_id, revision.version⟩ && AtomPolicy.validVersion revision.version &&
          revision_role revision == some selected.role &&
          workbenchText request "atom_id" == some (atom_revision_ref_id revision) &&
          (workbenchText request "expected_updated_at").all (· == selected.updated_at) &&
          atom_revision_editable revision.family (selected.role == TicketAtomRole.asset.role_name) revision.status
  | _ => false

private def selector_text : AtomPolicy.SourceSelector → String
  | .active id => id
  | .nonDraft ref => s!"{ref.atomId}@{ref.version}"
  | .draft ref => exactDraftReference ref

def admits_authoring_basis (request : Value) (mode : AuthoringMode)
    (selected : Option AuthoringEditBasis) : Bool :=
  let copy := (workbenchField request "copy").any (conforms 1 (.literalBool true))
  let edit := (workbenchField request "edit").any (conforms 1 (.literalBool true))
  let source := workbenchText request "atom_id"
  let expected := workbenchText request "expected_updated_at"
  let selector := match mode with
    | .create => none
    | .copy source | .revise source => some source
    | .edit ref => selected.map fun basis =>
        if atom_revision_ref_id basis.revision == exactDraftReference ref then .draft ref else .nonDraft ref
  selectAuthoringMode selector copy edit expected == some mode &&
    source == selector.map selector_text &&
    match mode with
    | .create => selected.isNone
    | .edit _ => admits_edit_basis request mode selected
    | .copy source | .revise source => selected.any fun basis =>
        let revision := basis.revision
        let row : AtomPolicy.Revision :=
          ⟨⟨revision.atom_id, revision.version⟩, .atom revision.family, revision.status⟩
        AtomPolicy.validVersion revision.version &&
          revision_role revision == some basis.role &&
          AtomPolicy.selectAuthoringSource source [row] == some row

def admits_authoring_destination (mode : AuthoringMode) (selected : Option AuthoringEditBasis)
    (destination : AtomRevision) : Bool :=
  let revision := AtomPolicy.validAtomRevisionRef s!"{destination.atom_id}@{destination.version}"
  let role := revision_role destination
  let new_revision := (role.bind find_atom_revision_lifecycle).any fun rule =>
    (atom_status_groups_for_role rule.atom_role).any fun (status, group) =>
      status == destination.status && group.is_within rule.initial_group
  revision && role.isSome && match mode with
  | .create => new_revision && destination.version == 1
  | .copy _ => new_revision && destination.version == 1 &&
      selected.any fun source => destination.atom_id != source.revision.atom_id
  | .revise _ => new_revision && selected.any (fun source =>
      destination.atom_id == source.revision.atom_id && source.revision.version < destination.version)
  | .edit ref => destination.atom_id == ref.atomId && destination.version == ref.version &&
      selected.any fun source => destination.status == source.revision.status

structure AuthoringPlan where
  revision : AtomRevision
  path : String
  header : String
  content : String

structure StatusBasis where
  role : String
  entity : ModelEntity
  source : AtomRevision
  before : Lean.Json
  population : List LifecyclePopulationEntry
  validate_formal : Lean.Json → Except String Unit
  replacement_links : List (String × Nat)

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


def validate_status_destination (basis : StatusBasis) (move : LifecycleTransition) (candidate : Lean.Json) :
    Except String AtomRevision :=
  validate_lifecycle_destination move basis.entity candidate basis.before basis.source
    basis.population basis.validate_formal basis.replacement_links

end AtomLifecycle.Solution
