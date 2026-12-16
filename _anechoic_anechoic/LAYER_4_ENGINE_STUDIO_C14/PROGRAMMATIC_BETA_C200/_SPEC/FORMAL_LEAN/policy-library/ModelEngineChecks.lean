import PilotGuarantees
import ModelEngineFixtures
import BehaviorTraits.end_failed_invocations_without_retry_or_fallback
import BehaviorTraits.use_declared_model

open Anechoic.Programmatic FormalSpec ModelCompiler ModelEngineFixtures

private def declared_value (model : Option Nat) (_ : Unit) : Option Nat := model

example : uses_declared_model declared_value (fun model _ => model) := by
  intro model key
  rfl

example : ¬ uses_declared_model declared_value (fun _ _ => some 2) := by
  intro uses_model
  have changed := uses_model (some 3) ()
  simp [declared_value] at changed

example : ¬ uses_declared_model declared_value (fun model _ => some (model.getD 2)) := by
  intro uses_model
  have missing := uses_model none ()
  simp [declared_value] at missing

#guard execution_contract.caller.permits "Engine Runtime" && execution_contract.caller.permits "API Backend"
#guard execution_contract.side_effects.contains (.db "canon.ops_canon_attempts" .rw)

theorem contract_effects_match_execution (binding : FormalSpec.Api.IpcBinding) :
    (ModelCompiler.Contract.build_model binding).side_effects.database_writes =
      ModelCompiler.execution_contract.side_effects := rfl

example (receipt : PublicationReceipt "attempt-1" basis candidate) :
    receipt.committed_attempt_id = "attempt-1" := by
  fail_if_success
    have : PublicationReceipt "attempt-2" basis candidate := receipt
  fail_if_success
    have : PublicationReceipt "attempt-1" basis { candidate with model_hash := "different" } := receipt
  exact receipt.attempt_matches

example : True := by
  fail_if_success
    have : StepResult ValidatedCandidate := ⟨.ok none, []⟩
  fail_if_success
    have : ActiveInputs { basis with active_input_hash := "different" } :=
      (⟨[], basis.active_input_hash, rfl⟩ : ActiveInputs basis)
  fail_if_success
    have : StepResult (ActiveInputs basis) :=
      { result := .ok ⟨[], basis.active_input_hash, rfl⟩, warnings := [],
        confirmed_effects := publication_effects }
  trivial

#guard match execute .empty with
  | .done effects [] => effects == publication_effects ++ record_effects false
  | _ => false
#guard match execute .all_skipped with
  | .done effects [⟨"manifest", "invalid"⟩] => effects == publication_effects ++ record_effects true
  | _ => false
private def reports_db_failure (scenario : Scenario) (expected : DatabaseFailure) (expected_trace : String) : Bool :=
  match execute scenario with
  | .failed ⟨.internal_error (.database actual) trace, []⟩ effects [] =>
    actual == expected && trace == expected_trace && effects == record_effects false
  | _ => false

#guard ([.database_unavailable ⟨"project", "project-storage"⟩, .table_read_failed ⟨"atom_processor", "mrt_atoms"⟩,
    .unexpected_table_structure ⟨"atom_processor", "mrt_atoms"⟩ ⟨"atom_id: VARCHAR", "atom_id: BIGINT"⟩] :
      List DatabaseFailure).all (fun failure => reports_db_failure (.read_failure failure) failure "read trace")
#guard ([.table_write_failed ⟨"canon", "mrt_model"⟩ "publish-tx", .commit_outcome_unknown "publish-tx"] :
      List DatabaseFailure).all (fun failure => reports_db_failure (.write_failure failure) failure "commit trace")
#guard match execute .committed with
  | .done effects [] => effects == publication_effects ++ record_effects false
  | _ => false

private def check_failed_rows (records : BuildRecords) :
    Except RecordingError (RecordingReceipt records) :=
  match records.attempt, records.issues with
  | ⟨"attempt-3", .failed, [.internal_error .compile_failed "compiler unavailable"]⟩,
    [⟨"attempt-3", .inl ⟨"manifest", "invalid"⟩⟩,
     ⟨"attempt-3", .inr (.internal_error .compile_failed "compiler unavailable")⟩] => commit_records records
  | _, _ => .error (.failed "wrong rows")

#guard match run_build_model basis "attempt-3" (observe .compiler_failure) check_failed_rows with
  | .failed _ effects _ => effects == record_effects true
  | _ => false

theorem solution_records_before_reply :
    (match run_build_model basis "attempt-4" (observe .committed)
        (fun _ => .error (.database (.commit_outcome_unknown "recorder-tx") "receipt lost")) with
     | .failed ⟨.internal_error (.database (.commit_outcome_unknown "recorder-tx")) "receipt lost", []⟩ effects [] =>
         effects == publication_effects
     | _ => false) = true := by native_decide

#guard
  let run := run_build_model basis "attempt-5" (observe .compiler_failure)
    (fun _ => .error (.failed "cannot record"))
  match run with
  | .failed ⟨.internal_error .compile_failed "compiler unavailable",
      [.internal_error .record_outcome_failed "cannot record"]⟩ [] [_] => true
  | _ => false
