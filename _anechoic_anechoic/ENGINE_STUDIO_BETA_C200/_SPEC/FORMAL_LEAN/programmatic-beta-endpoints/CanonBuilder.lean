import DatabaseFailure
import FormalActivationInputs
import CanonBuildRun
import CanonAtomInputs
import CanonDeclarations
import BehaviorTraits.deliver_every_failure_to_the_caller
import BehaviorTraits.derive_status_from_errors
import BehaviorTraits.reply_correlation
import BehaviorTraits.confirm_effects_before_reporting_success

namespace CanonBuilder

open FormalSpec
open Anechoic.Programmatic (RuntimeScope FormalWork DatabaseFailure Component FormalInput FormalReceipt
  Attempt RuntimeState InstalledFramework BootInput step)
open Anechoic.CanonAttempt (Store Diagnostic)
open Anechoic.LocalDatabase (SqlStatement)
open Anechoic.CanonBuildRun (Admission Completion)

inductive BuildFailure where
  | database (cause : DatabaseFailure)
  | read_inputs_failed
  | compile_failed
  | publish_failed
  | record_attempt_failed

abbrev BuildError := CallError BuildFailure
abbrev BuildReply := Api.Reply BuildError Api.Warning
abbrev BuildExecution := Execution BuildError Api.Warning Access

structure Invocation (Basis : Type) where
  scope : RuntimeScope
  attempt_id : String
  basis : Basis

structure ReadInputs (basis : Basis) where
  observed_basis : Basis
  matches_basis : observed_basis = basis
  snapshot_rows : List (String × List String)

structure PublicationReceipt (invocation : Invocation Basis) (candidate : Candidate) where
  committed_invocation : Invocation Basis
  installed_candidate : Candidate
  database_commit : Anechoic.LocalDatabase.CommitReceipt
  output_pin : String
  matches_invocation : committed_invocation = invocation
  matches_candidate : installed_candidate = candidate
  commit_id_present : database_commit.commit_id ≠ ""
  output_pin_present : output_pin ≠ ""

inductive Step (invocation : Invocation Basis) (Candidate : Type) : Type → Type where
  | read (query : SqlStatement) : Step invocation Candidate (ReadInputs invocation.basis)
  | compile (inputs : ReadInputs invocation.basis) : Step invocation Candidate Candidate
  | publish (candidate : Candidate) : Step invocation Candidate (PublicationReceipt invocation candidate)

abbrev BuildGraph (invocation : Invocation Basis) (Candidate : Type) :=
  Graph (Step invocation Candidate) Access

def read_inputs {invocation : Invocation Basis} (query : SqlStatement)
    (next : ReadInputs invocation.basis → BuildGraph invocation Candidate) :
    BuildGraph invocation Candidate :=
  .call (.read query) next

def compile_inputs {invocation : Invocation Basis}
    (inputs : ReadInputs invocation.basis) (next : Candidate → BuildGraph invocation Candidate) :
    BuildGraph invocation Candidate :=
  .call (.compile inputs) next

def publication_effects (access : Api.Access) : List Access :=
  (Api.SideEffects.from_access (access := access) (.db .rw)).database_writes.filter fun table =>
    table != .db "canon.ops_canon_attempts" .rw && table != .db "canon.ops_canon_compile_issues" .rw

def commit_publication_and_applied_hashes (candidate : Candidate) (access : Api.Access) :
    BuildGraph invocation Candidate :=
  .call (.publish candidate) fun _ => .finish (publication_effects access)

theorem publication_requires_confirmed_effects {invocation : Invocation Basis}
    (candidate : Candidate) (access : Api.Access) :
    (commit_publication_and_applied_hashes (invocation := invocation) candidate access).has_effect_evidence
      (fun {_} step => match step with
        | .publish _ => publication_effects access
        | _ => []) [] := by
  simp [commit_publication_and_applied_hashes, Graph.has_effect_evidence]

def publication_matches (query : SqlStatement) (effects : List Access) :
    BuildGraph invocation Candidate → Prop
  | .call (.read actual_query) next =>
    actual_query = query ∧ ∀ inputs, match next inputs with
      | .call (.compile actual_inputs) compile_next =>
        actual_inputs = inputs ∧ ∀ candidate, match compile_next candidate with
          | .call (.publish actual_candidate) publish_next =>
            actual_candidate = candidate ∧ ∀ receipt, match publish_next receipt with
              | .finish actual_effects => actual_effects = effects
              | _ => False
          | _ => False
      | _ => False
  | _ => False

structure BuildSolution (invocation : Invocation Basis) (Candidate : Type) where
  owner : Component
  work : FormalWork
  publication : BuildGraph invocation Candidate
  candidate_warnings : Candidate → List Api.Warning := fun _ => []

def is_unknown_commit : BuildError → Bool
  | .internal_error (.database (.commit_outcome_unknown _)) _ => true
  | _ => false

def BuildSolution.plan {invocation : Invocation Basis} (solution : BuildSolution invocation Candidate) :
    Anechoic.CanonBuildRun.Plan :=
  ⟨solution.owner, invocation.scope, invocation.attempt_id, solution.work, true⟩

private def error_code : BuildFailure → String
  | .database cause => cause.kind.code
  | .read_inputs_failed => "read_inputs_failed"
  | .compile_failed => "compile_failed"
  | .publish_failed => "publish_failed"
  | .record_attempt_failed => "record_attempt_failed"

private def diagnostics (report : Report BuildError Api.Warning) : List Diagnostic :=
  report.warnings.map (fun warning => ⟨.warning, "manifest_warning", warning.diagnostic, none, warning.source⟩) ++
    report.errors.map fun
      | .invalid_input message => ⟨.error, "invalid_input", message, none, none⟩
      | .internal_error cause trace => ⟨.error, error_code cause, error_code cause, some trace, none⟩

structure BuildCompletion extends Completion BuildError Api.Warning where
  runtime_commit : Option FormalReceipt

private def observe_publication {output : Type} (observed : Option String)
    (endpoint : Step invocation Candidate output) (result : output) : Option String :=
  match endpoint with
  | .publish _ => some result.output_pin
  | _ => observed

private def runtime_receipt (input : FormalInput) (plan : Anechoic.CanonBuildRun.Plan)
    (started : Anechoic.CanonAttempt.Started) (pin : String) : Option FormalReceipt := do
  let submitted := started.witness.invocation
  if input.scope != plan.scope || submitted.basis.generationPins != [input.anechoicGeneration] ||
      !submitted.basis.formalInputs.any (·.manifest == input.manifest) then none else
  match plan.owner, plan.work with
  | .projectStructure, .structure model identities =>
    if identities == input.hashes.componentIdentities then
      some ⟨input.scope, input.invocationId, input.manifest, input.anechoicGeneration,
        .projectStructure, pin, some model, none⟩
    else none
  | .architecture, .architecture model structure_pin declarations =>
    if declarations == input.hashes.architectureDeclarations then
      some ⟨input.scope, input.invocationId, input.manifest, input.anechoicGeneration,
        .architecture, pin, some model, some structure_pin⟩
    else none
  | _, _ => none

def BuildSolution.execute {invocation : Invocation Basis} (solution : BuildSolution invocation Candidate)
    (input : FormalInput) (admitted : Admission solution.plan) (store : Store) (trace : String)
    (observe : {output : Type} → Step invocation Candidate output → Observation output BuildError Api.Warning Access) :
    BuildCompletion :=
  let perform := fun {output : Type} (step : Step invocation Candidate output) =>
    match step with
    | .compile inputs =>
      let observed := observe (.compile inputs)
      let warnings := observed.result.toOption.toList.flatMap solution.candidate_warnings
      { observed with warnings := observed.warnings ++ warnings }
    | .publish candidate =>
      let observed := observe (.publish candidate)
      if observed.result.toOption.any (fun receipt =>
          receipt.database_commit.connection != store.project.writer ||
          receipt.database_commit.transaction_id != invocation.attempt_id ++ "/publish") then
        let fault := BuildFailure.database (.commit_outcome_unknown (invocation.attempt_id ++ "/publish"))
        { observed with result := .error ⟨.internal_error fault trace, []⟩, confirmed_effects := [] }
      else observed
    | step => observe step
  let record_error := Anechoic.CanonBuildRun.record_failure store .database .record_attempt_failed
  let (completed, evidence) := Anechoic.CanonBuildRun.execute_observed admitted store trace
    (fun () => solution.publication.run_observed perform observe_publication none)
    (fun error =>
        let code := match error with
          | .invalid_input message => message
          | .internal_error cause _ => error_code cause
        (code, is_unknown_commit error))
    diagnostics record_error
  let receipt := if completed.terminal.any (·.outcome == .committed) then
    evidence.join.bind (runtime_receipt input solution.plan admitted.attempt)
  else none
  ⟨completed, receipt⟩

def BuildCompletion.advance_runtime (completion : BuildCompletion)
    (installed : InstalledFramework) (boot : BootInput) (state : RuntimeState) : Option RuntimeState := do
  let receipt ← completion.runtime_commit
  match receipt.publisher with
  | .projectStructure => step installed boot state (.commitStructure receipt)
  | .architecture => step installed boot state (.commitArchitecture receipt)
  | _ => none

end CanonBuilder
