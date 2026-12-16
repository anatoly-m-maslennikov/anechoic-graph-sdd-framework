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

#guard rebuild_model.caller.permits "Engine Runtime" && rebuild_model.caller.permits "API Backend"
#guard rebuild_model.side_effects.contains (.db "canon.ops_canon_attempts" .rw)

theorem contract_effects_match_execution (binding : FormalSpec.Api.IpcBinding) :
    (ModelCompiler.Contract.rebuild_model binding).side_effects.database_writes =
      ModelCompiler.rebuild_model.side_effects := rfl

example (receipt : PublicationReceipt "attempt-1" basis candidate .hashes_only) :
    receipt.committed_attempt_id = "attempt-1" := by
  fail_if_success
    have : PublicationReceipt "attempt-2" basis candidate .hashes_only := receipt
  fail_if_success
    have : PublicationReceipt "attempt-1" basis candidate .model_and_hashes := receipt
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
  | .done effects [] => effects == record_effects false
  | _ => false
#guard match execute .cleared with
  | .done effects [] => effects == publication_effects ++ record_effects false
  | _ => false
#guard match execute .all_skipped with
  | .failed ⟨.internal_error .compile_failed "all skipped", []⟩ effects [_] => effects == record_effects true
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

theorem changed_hashes_commit_only_hashes :
    hashes_changed.publication_scope candidate = some .hashes_only := by rfl

#guard match run_rebuild_model hashes_changed "attempt-1" (observe .committed) commit_records with
  | .done effects [] => effects == applied_hash_effects ++ record_effects false
  | _ => false

#guard
  let failure := DatabaseFailure.commit_outcome_unknown "hashes-tx"
  match run_rebuild_model hashes_changed "attempt-1" (observe (.write_failure failure)) commit_records with
  | .failed ⟨.internal_error (.database actual) "commit trace", []⟩ effects [] =>
      actual == failure && effects == record_effects false
  | _ => false

private def check_failed_rows (records : BuildRecords) :
    Except RecordingError (RecordingReceipt records) :=
  match records.attempt, records.issues with
  | ⟨"attempt-3", .failed, [.internal_error .compile_failed "all skipped"]⟩,
    [⟨"attempt-3", .inl ⟨"manifest", "invalid"⟩⟩,
     ⟨"attempt-3", .inr (.internal_error .compile_failed "all skipped")⟩] => commit_records records
  | _, _ => .error (.failed "wrong rows")

#guard match run_rebuild_model basis "attempt-3" (observe .all_skipped) check_failed_rows with
  | .failed _ effects _ => effects == record_effects true
  | _ => false

#guard
  let run := run_rebuild_model basis "attempt-4" (observe .committed)
    (fun _ => .error (.database (.commit_outcome_unknown "recorder-tx") "receipt lost"))
  match run with
  | .failed ⟨.internal_error (.database (.commit_outcome_unknown "recorder-tx")) "receipt lost", []⟩ effects [] =>
      effects == publication_effects
  | _ => false

#guard
  let run := run_rebuild_model basis "attempt-5" (observe .all_skipped)
    (fun _ => .error (.failed "cannot record"))
  match run with
  | .failed ⟨.internal_error .compile_failed "all skipped",
      [.internal_error .record_outcome_failed "cannot record"]⟩ [] [_] => true
  | _ => false
