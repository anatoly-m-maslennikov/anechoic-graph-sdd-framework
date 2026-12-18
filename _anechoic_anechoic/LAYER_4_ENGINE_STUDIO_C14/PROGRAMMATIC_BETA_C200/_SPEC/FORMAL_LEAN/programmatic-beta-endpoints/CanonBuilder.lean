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
open Anechoic.Programmatic (RuntimeScope FormalWork DatabaseFailure Component)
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
  commit_id : String
  matches_invocation : committed_invocation = invocation
  matches_candidate : installed_candidate = candidate
  commit_id_present : commit_id ≠ ""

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

def reply (build : BuildExecution) : BuildReply :=
  match build.reply.errors with
  | [] => { result := .success, warnings := build.reply.warnings }
  | first :: rest => { result := .fail ⟨first, rest⟩, warnings := build.reply.warnings }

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

def BuildSolution.execute {invocation : Invocation Basis} (solution : BuildSolution invocation Candidate)
    (admitted : Admission solution.plan) (store : Store) (trace : String)
    (observe : {output : Type} → Step invocation Candidate output → Observation output BuildError Api.Warning Access) :
    Completion BuildError Api.Warning :=
  let perform := fun {output : Type} (step : Step invocation Candidate output) =>
    match step with
    | .compile inputs =>
      let observed := observe (.compile inputs)
      let warnings := observed.result.toOption.toList.flatMap solution.candidate_warnings
      { observed with warnings := observed.warnings ++ warnings }
    | step => observe step
  let record_error := Anechoic.CanonBuildRun.record_failure store .database .record_attempt_failed
  Anechoic.CanonBuildRun.execute admitted store trace (fun () => solution.publication.run perform)
    (fun error =>
        let code := match error with
          | .invalid_input message => message
          | .internal_error cause _ => error_code cause
        (code, is_unknown_commit error))
    diagnostics record_error

end CanonBuilder
