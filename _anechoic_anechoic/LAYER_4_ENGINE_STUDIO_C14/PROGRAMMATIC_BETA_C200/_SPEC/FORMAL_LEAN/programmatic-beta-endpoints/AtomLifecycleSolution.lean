import C200
import C213

open FormalSpec Anechoic.Programmatic

namespace AtomLifecycle.Solution

open Anechoic.Model Anechoic.RelationModel
open Anechoic.Programmatic.Endpoint

def create_spec := endpointContract Endpoint.atom_lifecycle_create_update_atom
def change_spec := endpointContract Endpoint.atom_lifecycle_change_atom_status

abbrev AdmittedReply (spec : Endpoint.Contract) := { reply // acceptsReply spec reply }

abbrev FailureReply (spec : Endpoint.Contract) :=
  { reply : AdmittedReply spec // replyKind reply.val ≠ .succeeded }

abbrev PreflightFailure (spec : Endpoint.Contract) :=
  { rejected : FailureReply spec //
    replyKind rejected.val.val == .refused || replyKind rejected.val.val == .failed }

def settle {spec : Endpoint.Contract} :
    Except (FailureReply spec) (AdmittedReply spec) → AdmittedReply spec
  | .ok reply => reply
  | .error rejected => rejected.val

abbrev SavedSource :=
  { source : Value // conforms 32 authoredAtomResult (.object [("source", source)]) }

structure AuthoringPorts (Request : Type) where
  read_basis : Request → Except (PreflightFailure create_spec) (ModelEntity × AuthoringMode)
  apply_and_read : Request → AuthoringMode → CompiledEntity → List Step →
    Except (FailureReply create_spec) SavedSource

structure StatusBasis where
  role : String
  entity : ModelEntity
  source : AtomRevision
  before : Lean.Json
  candidate : Lean.Json
  population : List LifecyclePopulationEntry
  validate_formal : Lean.Json → Except String Unit
  replacement_links : List (String × Nat)

structure StatusPorts (Request : Type) where
  read_basis : Request → Except (PreflightFailure change_spec) StatusBasis
  apply_and_read : Request → LifecycleTransition → List Step →
    Except (FailureReply change_spec) AtomPolicy.AtomRef

def create_update_type (contract : Api.ApcContract access) : Type :=
  AuthoringPorts contract.input.parameters → contract.input.parameters → contract.output

def change_status_type (contract : Api.ApcContract access) : Type :=
  StatusPorts contract.input.parameters → contract.input.parameters → contract.output

def source_reply (saved : SavedSource) : AdmittedReply create_spec :=
  ⟨.succeeded (.object [("source", saved.val)]), by
    have valid : conforms 32 create_spec.output (.object [("source", saved.val)]) = true := saved.property
    simp only [acceptsReply, replyKind, confirmedSuccessEffects, valid, Bool.not_true]
    rfl⟩

def status_reply (saved : AtomPolicy.AtomRef) : AdmittedReply change_spec :=
  ⟨.succeeded (statusChangeReference saved), rfl⟩

private def diagnostic_message (message : String) : String :=
  if message.isEmpty then "No diagnostic was supplied." else message

private theorem diagnostic_nonempty (message : String) :
    (diagnostic_message message).isEmpty = false := by
  cases h : message.isEmpty <;> simp [diagnostic_message, h]

def invalid_model (message : String) : FailureReply create_spec :=
  ⟨⟨.failed ⟨.internalError, "invalid_model_entity", diagnostic_message message⟩, by
      simp only [acceptsReply, replyKind, validError, diagnostic_nonempty]
      rfl⟩, by intro equal; cases equal⟩

def invalid_move (message : String) : FailureReply change_spec :=
  ⟨⟨.refused ⟨.invalidInput, "invalid_input", diagnostic_message message⟩, by
      simp only [acceptsReply, replyKind, validError, diagnostic_nonempty]
      rfl⟩, by intro equal; cases equal⟩

def unresolved_status_rule : FailureReply change_spec :=
  ⟨⟨.failed ⟨.internalError, "unresolved_model_rule",
      "The admitted Model has no unique lifecycle for this Role."⟩, by decide⟩, by decide⟩

def missing_authoring_solution : FailureReply create_spec :=
  ⟨⟨.failed ⟨.internalError, "internal_error", "The Endpoint has no registered Solution."⟩, by decide⟩, by decide⟩

def missing_status_solution : FailureReply change_spec :=
  ⟨⟨.failed ⟨.internalError, "internal_error", "The Endpoint has no registered Solution."⟩, by decide⟩, by decide⟩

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

def validate_status_request (request : Value) (basis : StatusBasis) :
    Except (FailureReply change_spec) LifecycleTransition := do
  let some target := workbenchText request "target_status"
    | throw (invalid_move "Missing target_status")
  let move ← (resolve_status_move basis.role basis.source.status target).mapError fun
    | .unresolved_model_rule => unresolved_status_rule
    | .invalid_move => invalid_move "The admitted Model refuses this Status move."
  (validate_lifecycle_transition move basis.entity basis.candidate basis.before basis.source
    basis.population basis.validate_formal basis.replacement_links).mapError invalid_move
  return move

end AtomLifecycle.Solution
