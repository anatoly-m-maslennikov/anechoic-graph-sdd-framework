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
  read_basis : Request → Except (PreflightFailure create_spec) AuthoringBasis
  plan_destination : Request → AuthoringBasis → CompiledEntity →
    Except (PreflightFailure create_spec) AtomRevision
  apply_and_read : Request → AuthoringMode → CompiledEntity → AtomRevision → List Step →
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

structure SavedStatus where
  ref : AtomPolicy.AtomRef
  status : String

structure StatusPorts (Request : Type) where
  read_basis : Request → Except (PreflightFailure change_spec) StatusBasis
  plan_destination : Request → StatusBasis → LifecycleTransition →
    Except (PreflightFailure change_spec) AtomPolicy.AtomRef
  apply_and_read : StatusBasis → LifecycleTransition → AtomPolicy.AtomRef → List Step →
    Except (FailureReply change_spec) SavedStatus

def create_update_type (contract : Api.ApcContract access) : Type :=
  AuthoringPorts contract.input.parameters → contract.input.parameters → contract.output

def change_status_type (contract : Api.ApcContract access) : Type :=
  StatusPorts contract.input.parameters → contract.input.parameters → contract.output

def source_reply (expected : AtomRevision) (saved : SavedSource) : AdmittedReply create_spec :=
  if workbenchText saved.val "atom_id" != some expected.atom_id ||
      workbenchText saved.val "ref_id" != some (atom_revision_ref_id expected) ||
      workbenchText saved.val "status" != some expected.status ||
      !(match workbenchField saved.val "version" with
        | some (.integer version) => version == Int.ofNat expected.version
        | _ => false) then
    ⟨.unknown ⟨.outcomeUnknown, "outcome_unknown", "Readback differs from the planned revision."⟩, by decide⟩
  else ⟨.succeeded (.object [("source", saved.val)]), by
    have valid : conforms 32 create_spec.output (.object [("source", saved.val)]) = true := saved.property
    simp only [acceptsReply, replyKind, confirmedSuccessEffects, valid, Bool.not_true]
    rfl⟩

def status_reply (saved : AtomPolicy.AtomRef) : AdmittedReply change_spec :=
  let reply := Reply.succeeded (statusChangeReference saved)
  if accepted : acceptsReply change_spec reply then ⟨reply, accepted⟩
  else ⟨.unknown ⟨.outcomeUnknown, "outcome_unknown", "Saved revision has an invalid Ref ID."⟩, by decide⟩

def invalid_authoring_basis : FailureReply create_spec :=
  ⟨⟨.refused ⟨.invalidInput, "invalid_input", "The selected revision does not match the requested Atom operation."⟩, by decide⟩, by decide⟩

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

def settle_saved_status (move : LifecycleTransition) (expected : AtomPolicy.AtomRef)
    (saved : SavedStatus) : AdmittedReply change_spec :=
  if saved.ref == expected && saved.status == move.to_status then status_reply saved.ref
  else ⟨.unknown ⟨.outcomeUnknown, "outcome_unknown", "Readback differs from the planned revision."⟩, by decide⟩

def validate_status_request (request : Value) (basis : StatusBasis) :
    Except (FailureReply change_spec) LifecycleTransition := do
  unless matches_requested_revision request basis.source do
    throw (invalid_move "The selected revision does not match the requested ID and Version.")
  let some target := workbenchText request "target_status"
    | throw (invalid_move "Missing target_status")
  let move ← (resolve_status_move basis.role basis.source.status target).mapError fun
    | .unresolved_model_rule => unresolved_status_rule
    | .invalid_move => invalid_move "The admitted Model refuses this Status move."
  (validate_lifecycle_transition move basis.entity basis.candidate basis.before basis.source
    basis.population basis.validate_formal basis.replacement_links).mapError invalid_move
  return move

end AtomLifecycle.Solution
