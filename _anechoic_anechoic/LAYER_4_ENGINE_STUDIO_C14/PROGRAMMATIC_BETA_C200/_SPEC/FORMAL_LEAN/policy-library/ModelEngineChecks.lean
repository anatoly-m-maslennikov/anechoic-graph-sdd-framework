import PilotGuarantees
import ModelCompilerRecords
import BehaviorTraits.end_failed_invocations_without_retry_or_fallback

open FormalSpec ModelCompiler

#guard rebuild_model.caller.permits "Engine Runtime" && rebuild_model.caller.permits "API Backend"
#guard rebuild_model.side_effects.contains (.db "canon.ops_canon_attempts" .rw)

theorem contract_effects_match_execution (binding : FormalSpec.Api.IpcBinding) :
    (ModelCompiler.Contract.rebuild_model binding).side_effects.database_writes =
      ModelCompiler.rebuild_model.side_effects := rfl

private inductive Scenario where
  | empty
  | cleared
  | all_skipped
  | read_failed
  | commit_unknown
  | committed
  deriving DecidableEq

private def basis : BuildBasis := ⟨"project", "active-input", "canonical", none⟩
private def candidate : ValidatedCandidate := ⟨"model", "templates", [("manifest", "hash")]⟩

private def observe (scenario : Scenario) :
    {output : Type} → Endpoint output → StepResult output
  | _, .read_model_inputs _ =>
    if scenario = .read_failed then ⟨.error ⟨.internal_error .read_failed "read trace", []⟩, []⟩
    else ⟨.ok (if scenario = .empty || scenario = .cleared then [] else ["manifest"]), []⟩
  | _, .compile _ _ =>
    if scenario = .all_skipped then
      ⟨.error ⟨.internal_error .compile_failed "all skipped", []⟩, [⟨"manifest", "invalid"⟩]⟩
    else ⟨.ok candidate, []⟩
  | _, .publish attempt_id invoked compiled =>
    if scenario = .commit_unknown then
      ⟨.error ⟨.internal_error .outcome_unknown "commit trace", []⟩, []⟩
    else ⟨.ok ⟨attempt_id, invoked, compiled, "commit", rfl, rfl, rfl, by decide⟩, []⟩

example (receipt : PublicationReceipt "attempt-1" basis candidate) :
    receipt.committed_attempt_id = "attempt-1" := by
  fail_if_success
    have : PublicationReceipt "attempt-2" basis candidate := receipt
  exact receipt.attempt_matches

example : True := by
  fail_if_success
    have : StepResult ValidatedCandidate := ⟨.ok none, []⟩
  fail_if_success
    have : StepResult ActiveInputs :=
      { result := .ok [], warnings := [], confirmed_effects := publication_effects }
  trivial

private def commit_records (records : BuildRecords) :
    Except RecordingError (RecordingReceipt records) :=
  .ok ⟨records, rfl, "records-commit", by decide⟩

private def execute (scenario : Scenario) : rebuild_model.output :=
  let input := if scenario = .empty then { basis with published := some candidate } else basis
  run_rebuild_model input "attempt-1" (observe scenario) commit_records

#guard match execute .empty with
  | .done effects [] => effects == record_effects false
  | _ => false
#guard match execute .cleared with
  | .done effects [] => effects == publication_effects ++ record_effects false
  | _ => false
#guard match execute .all_skipped with
  | .failed ⟨.internal_error .compile_failed "all skipped", []⟩ effects [_] => effects == record_effects true
  | _ => false
#guard match execute .read_failed with
  | .failed ⟨.internal_error .read_failed "read trace", []⟩ effects [] => effects == record_effects false
  | _ => false
#guard match execute .commit_unknown with
  | .failed ⟨.internal_error .outcome_unknown "commit trace", []⟩ effects [] => effects == record_effects false
  | _ => false
#guard match execute .committed with
  | .done effects [] => effects == publication_effects ++ record_effects false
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
    (fun _ => .error (.outcome_unknown "receipt lost"))
  match run with
  | .failed ⟨.internal_error .record_outcome_unknown "receipt lost", []⟩ effects [] =>
      effects == publication_effects
  | _ => false

#guard
  let run := run_rebuild_model basis "attempt-5" (observe .all_skipped)
    (fun _ => .error (.failed "cannot record"))
  match run with
  | .failed ⟨.internal_error .compile_failed "all skipped",
      [.internal_error .record_outcome_failed "cannot record"]⟩ [] [_] => true
  | _ => false
