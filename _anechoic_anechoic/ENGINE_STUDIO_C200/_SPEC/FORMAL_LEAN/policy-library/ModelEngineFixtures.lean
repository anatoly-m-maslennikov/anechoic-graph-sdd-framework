import ModelCompilerSolution

open Anechoic.Programmatic FormalSpec ModelCompiler

namespace ModelEngineFixtures

inductive Scenario where
  | empty
  | all_skipped
  | compiler_failure
  | read_failure (failure : DatabaseFailure)
  | write_failure (failure : DatabaseFailure)
  | committed
  deriving DecidableEq

def basis : BuildBasis := ⟨"project", "active-input", "canonical"⟩
def candidate : ValidatedCandidate :=
  ⟨⟨[("Atom", .str "compiled")], [("component_manifest", .str "resolved")]⟩, "model", [("manifest", "hash")]⟩

def observe (scenario : Scenario) :
    {output : Type} → BuildStep output → StepResult output
  | _, .read_model_inputs invoked =>
    match scenario with
    | .read_failure failure => ⟨.error ⟨.internal_error (.database failure) "read trace", []⟩, []⟩
    | _ =>
      let manifests := if scenario = .empty then [] else ["manifest"]
      ⟨.ok ⟨manifests, invoked.active_input_hash, rfl⟩, []⟩
  | _, .compile _ _ =>
    match scenario with
    | .empty => ⟨.ok { candidate with model_hash := "canonical", applied_hashes := [] }, []⟩
    | .all_skipped => ⟨.ok { candidate with model_hash := "canonical", applied_hashes := [] }, [⟨"manifest", "invalid"⟩]⟩
    | .compiler_failure =>
      ⟨.error ⟨.internal_error .compile_failed "compiler unavailable", []⟩, [⟨"manifest", "invalid"⟩]⟩
    | _ => ⟨.ok candidate, []⟩
  | _, .publish attempt_id invoked compiled =>
    match scenario with
    | .write_failure failure => ⟨.error ⟨.internal_error (.database failure) "commit trace", []⟩, []⟩
    | _ => ⟨.ok ⟨attempt_id, invoked, compiled, "commit", rfl, rfl, rfl, by decide⟩, []⟩

def commit_records (records : BuildRecords) :
    Except RecordingError (RecordingReceipt records) :=
  .ok ⟨records, rfl, "records-commit", by decide⟩

def execute (scenario : Scenario) : execution_contract.output :=
  run_build_model basis "attempt-1" (observe scenario) commit_records

end ModelEngineFixtures
