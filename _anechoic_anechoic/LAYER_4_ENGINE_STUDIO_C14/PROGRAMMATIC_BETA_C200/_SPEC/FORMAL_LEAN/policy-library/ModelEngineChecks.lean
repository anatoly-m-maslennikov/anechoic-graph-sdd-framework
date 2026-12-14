import PilotGuarantees
import ModelCompilerRecords
import BehaviorTraits.end_failed_invocations_without_retry_or_fallback

open FormalSpec ModelCompiler

#guard rebuild_model_contract.caller.permits "Engine Runtime" && rebuild_model_contract.caller.permits "API Backend"
#guard rebuild_model_contract.write_via_db_adapter_rw.contains "canon.ops_canon_attempts"

private inductive Scenario where
  | empty
  | all_skipped
  | read_failed
  | commit_unknown
  | committed
  deriving DecidableEq

private def basis : BuildBasis := ⟨"project", "staged-input", "canonical"⟩
private def candidate : ValidatedCandidate := ⟨"model", "templates", [("manifest", "hash")]⟩

private def observe (scenario : Scenario) :
    {output : Type} → Endpoint output → Observation output (CallError BuildFailure) ManifestWarning SideEffect
  | _, .read_model_inputs _ =>
    if scenario = .read_failed then ⟨.error ⟨.internal_error .read_failed "read trace", []⟩, [], []⟩
    else ⟨.ok (if scenario = .empty then [] else ["manifest"]), [], []⟩
  | _, .compile _ staged =>
    if scenario = .all_skipped then
      ⟨.error ⟨.internal_error .compile_failed "all skipped", []⟩, [⟨"manifest", "invalid"⟩], []⟩
    else ⟨.ok (if staged.isEmpty then none else some candidate), [], []⟩
  | _, .publish invoked compiled =>
    if scenario = .commit_unknown then
      ⟨.error ⟨.internal_error .outcome_unknown "commit trace", []⟩, [], []⟩
    else ⟨.ok ⟨invoked, compiled, "commit", rfl, rfl, by decide⟩, [], []⟩

private def commit_records (records : BuildRecords) :
    Except RecordingError (RecordingReceipt records) :=
  .ok ⟨records, rfl, "records-commit", by decide⟩

private def execute (scenario : Scenario) : Execution (CallError BuildFailure) ManifestWarning SideEffect :=
  run_rebuild_model basis "attempt-1" (observe scenario) commit_records

#guard (execute .empty).reply.status == .done && (execute .empty).confirmed_effects == [.write_build_records]
#guard (execute .all_skipped).reply.status == .failed &&
  (execute .all_skipped).reply.warnings.length == 1 && (execute .all_skipped).confirmed_effects == [.write_build_records]
#guard (execute .read_failed).reply.status == .failed &&
  (execute .read_failed).confirmed_effects == [.write_build_records]
#guard (execute .commit_unknown).confirmed_effects == [.write_build_records] &&
  match (execute .commit_unknown).reply.errors with
  | [.internal_error .outcome_unknown "commit trace"] => true
  | _ => false
#guard (execute .committed).reply.status == .done &&
  (execute .committed).confirmed_effects == [.write_new_model_to_db, .write_build_records]
#guard (attempt_result "attempt-1" (execute .all_skipped).reply).status == .failed &&
  match compile_issues "attempt-1" (execute .all_skipped).reply with
  | [⟨"attempt-1", .inl ⟨"manifest", "invalid"⟩⟩,
     ⟨"attempt-1", .inr (.internal_error .compile_failed "all skipped")⟩] => true
  | _ => false
#guard (attempt_result "attempt-2" (execute .commit_unknown).reply).status == .failed &&
  (compile_issues "attempt-2" (execute .commit_unknown).reply).isEmpty

private def check_failed_rows (records : BuildRecords) :
    Except RecordingError (RecordingReceipt records) :=
  match records.attempt, records.issues with
  | ⟨"attempt-3", .failed, [.internal_error .compile_failed "all skipped"]⟩,
    [⟨"attempt-3", .inl ⟨"manifest", "invalid"⟩⟩,
     ⟨"attempt-3", .inr (.internal_error .compile_failed "all skipped")⟩] => commit_records records
  | _, _ => .error (.failed "wrong rows")

#guard (run_rebuild_model basis "attempt-3" (observe .all_skipped) check_failed_rows).confirmed_effects ==
  [.write_build_records]

#guard
  let run := run_rebuild_model basis "attempt-4" (observe .committed)
    (fun _ => .error (.outcome_unknown "receipt lost"))
  run.confirmed_effects == [.write_new_model_to_db] && run.reply.status == .failed &&
  match run.reply.errors with
  | [.internal_error .record_outcome_unknown "receipt lost"] => true
  | _ => false

#guard
  let run := run_rebuild_model basis "attempt-5" (observe .all_skipped)
    (fun _ => .error (.failed "cannot record"))
  run.confirmed_effects.isEmpty && run.reply.warnings.length == 1 &&
  match run.reply.errors with
  | [.internal_error .compile_failed "all skipped", .internal_error .record_outcome_failed "cannot record"] => true
  | _ => false
