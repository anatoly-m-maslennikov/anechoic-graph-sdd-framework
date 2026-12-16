import ModelCompilerSolution

open Anechoic.Programmatic FormalSpec ModelCompiler

namespace ModelEngineFixtures

inductive Scenario where
  | empty
  | cleared
  | all_skipped
  | read_failure (failure : DatabaseFailure)
  | write_failure (failure : DatabaseFailure)
  | committed
  deriving DecidableEq

def basis : BuildBasis := ⟨"project", "active-input", "canonical", none⟩
def candidate : ValidatedCandidate := ⟨"model", "templates", [("manifest", "hash")]⟩

def observe (scenario : Scenario) :
    {output : Type} → Endpoint output → StepResult output
  | _, .read_model_inputs invoked =>
    match scenario with
    | .read_failure failure => ⟨.error ⟨.internal_error (.database failure) "read trace", []⟩, []⟩
    | _ =>
      let manifests := if scenario = .empty || scenario = .cleared then [] else ["manifest"]
      ⟨.ok ⟨manifests, invoked.active_input_hash, rfl⟩, []⟩
  | _, .compile _ _ =>
    if scenario = .all_skipped then
      ⟨.error ⟨.internal_error .compile_failed "all skipped", []⟩, [⟨"manifest", "invalid"⟩]⟩
    else ⟨.ok candidate, []⟩
  | _, .publish attempt_id invoked compiled scope =>
    match scenario with
    | .write_failure failure => ⟨.error ⟨.internal_error (.database failure) "commit trace", []⟩, []⟩
    | _ => ⟨.ok ⟨attempt_id, invoked, compiled, scope, "commit", rfl, rfl, rfl, rfl, by decide⟩, []⟩

def commit_records (records : BuildRecords) :
    Except RecordingError (RecordingReceipt records) :=
  .ok ⟨records, rfl, "records-commit", by decide⟩

def execute (scenario : Scenario) : rebuild_model.output :=
  let input := if scenario = .empty then { basis with published := some candidate } else basis
  run_rebuild_model input "attempt-1" (observe scenario) commit_records

def hashes_changed : BuildBasis :=
  { basis with published := some { candidate with applied_hashes := [("manifest", "previous")] } }

end ModelEngineFixtures
