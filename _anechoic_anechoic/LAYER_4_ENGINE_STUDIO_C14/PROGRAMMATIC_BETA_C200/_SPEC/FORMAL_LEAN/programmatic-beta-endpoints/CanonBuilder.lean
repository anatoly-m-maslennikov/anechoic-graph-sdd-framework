import DatabaseFailure
import FormalActivationInputs
import SolutionEntry
import BehaviorTraits.deliver_every_failure_to_the_caller
import BehaviorTraits.derive_status_from_errors
import BehaviorTraits.reply_correlation

namespace CanonBuilder

open FormalSpec Anechoic.Programmatic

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
  | read : Step invocation Candidate (ReadInputs invocation.basis)
  | compile (inputs : ReadInputs invocation.basis) : Step invocation Candidate Candidate
  | publish (candidate : Candidate) : Step invocation Candidate (PublicationReceipt invocation candidate)

abbrev BuildGraph (invocation : Invocation Basis) (Candidate : Type) :=
  Graph (Step invocation Candidate) Access

def read_inputs {invocation : Invocation Basis}
    (next : ReadInputs invocation.basis → BuildGraph invocation Candidate) :
    BuildGraph invocation Candidate :=
  .call .read next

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

structure AttemptRecord where
  scope : RuntimeScope
  attempt_id : String
  report : Report BuildError Api.Warning

structure AttemptReceipt (record : AttemptRecord) where
  committed_record : AttemptRecord
  matches_record : committed_record = record
  commit_id : String
  commit_id_present : commit_id ≠ ""

abbrev PersistAttempt := (record : AttemptRecord) → Except (BuildFailure × String) (AttemptReceipt record)

def record_build_outcome (invocation : Invocation Basis) (build : BuildExecution) (persist : PersistAttempt) :
    BuildExecution :=
  match persist ⟨invocation.scope, invocation.attempt_id, build.reply⟩ with
  | .ok _ =>
    let diagnostics := if build.reply.warnings.isEmpty && build.reply.errors.isEmpty then []
      else [.db "canon.ops_canon_compile_issues" .rw]
    { build with confirmed_effects :=
        build.confirmed_effects ++ [.db "canon.ops_canon_attempts" .rw] ++ diagnostics }
  | .error (cause, trace) =>
    { build with reply := { build.reply with errors := build.reply.errors ++ [.internal_error cause trace] } }

def reply (build : BuildExecution) : BuildReply :=
  match build.reply.errors with
  | [] => { result := .success, warnings := build.reply.warnings }
  | first :: rest => { result := .fail ⟨first, rest⟩, warnings := build.reply.warnings }

structure BuildSolution (invocation : Invocation Basis) (Candidate : Type) where
  publication : BuildGraph invocation Candidate
  complete : BuildExecution → PersistAttempt → BuildReply

def is_unknown_commit : BuildError → Bool
  | .internal_error (.database (.commit_outcome_unknown _)) _ => true
  | _ => false

end CanonBuilder
