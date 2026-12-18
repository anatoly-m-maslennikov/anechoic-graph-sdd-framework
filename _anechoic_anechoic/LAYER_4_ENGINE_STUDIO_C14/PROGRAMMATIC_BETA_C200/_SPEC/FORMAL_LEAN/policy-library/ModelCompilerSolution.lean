import ModelCompilerRecords
import SolutionImports
import BehaviorTraits.deliver_every_failure_to_the_caller

namespace ModelCompiler

open FormalSpec

namespace Solution.build_model

@[imports]
def imports : SolutionImports :=
  [.db_adapter .ro, .db_adapter .rw]

end Solution.build_model

structure ApplicableModel where
  declarations : List (String × Lean.Json)
  templates : List (String × Lean.Json)

structure ValidatedCandidate where
  model : ApplicableModel
  model_hash : String
  applied_hashes : List (String × String)

-- Runtime supplies this basis for the invocation.
structure BuildBasis where
  project : String
  active_input_hash : String
  canonical_model_hash : String

structure ActiveInputs (basis : BuildBasis) where
  manifests : List String
  observed_input_hash : String
  input_matches : observed_input_hash = basis.active_input_hash

-- The adapter confirms one commit for the Model, Templates, and Last handled hashes.
structure PublicationReceipt (attempt_id : String) (basis : BuildBasis) (candidate : ValidatedCandidate) where
  committed_attempt_id : String
  committed_basis : BuildBasis
  committed_candidate : ValidatedCandidate
  commit_id : String
  attempt_matches : committed_attempt_id = attempt_id
  basis_matches : committed_basis = basis
  candidate_matches : committed_candidate = candidate
  commit_id_present : commit_id ≠ ""

structure StepResult (output : Type) where
  result : Except (Errors (CallError BuildFailure)) output
  warnings : List ManifestWarning

inductive BuildStep : Type → Type where
  | read_model_inputs (basis : BuildBasis) : BuildStep (ActiveInputs basis)
  | compile (basis : BuildBasis) (active : ActiveInputs basis) : BuildStep ValidatedCandidate
  | publish (attempt_id : String) (basis : BuildBasis) (candidate : ValidatedCandidate) :
      BuildStep (PublicationReceipt attempt_id basis candidate)

def BuildStep.required_reads : BuildStep output → List Access
  | .read_model_inputs _ => [.db "atom_processor.mrt_atoms" .ro]
  | _ => []

def publication_effects : List Access :=
  [.db "canon.mrt_model" .rw, .db "canon.mrt_resolved_templates" .rw, .db "canon.ops_canon_applied" .rw]

def BuildStep.mechanisms : BuildStep output → List OperationMechanism
  | .publish _ _ _ => [.completion_event, .native_db_abort]
  | _ => [.completion_event]

def BuildStep.effects_on_success : BuildStep output → List Access
  | .publish _ _ _ => publication_effects
  | _ => []

def read_model_inputs (basis : BuildBasis)
    (next : ActiveInputs basis → Graph BuildStep Access) : Graph BuildStep Access :=
  .call (.read_model_inputs basis) next

def compile_model (basis : BuildBasis) (active : ActiveInputs basis)
    (next : ValidatedCandidate → Graph BuildStep Access) : Graph BuildStep Access :=
  .call (.compile basis active) next

def commit_model_templates_and_applied_hashes (attempt_id : String) (basis : BuildBasis)
    (candidate : ValidatedCandidate) : Graph BuildStep Access :=
  .call (.publish attempt_id basis candidate) fun _ =>
    .finish publication_effects

abbrev BuildExecution := Execution (CallError BuildFailure) ManifestWarning Access

abbrev PersistBuildRecords :=
  (records : BuildRecords) → Except RecordingError (RecordingReceipt records)

def reply (recorded : BuildExecution) : execution_contract.output :=
  recorded.to_reply

structure BuildModelSolution where
  publication : Graph BuildStep Access
  complete : BuildExecution → PersistBuildRecords → execution_contract.output

namespace Solution

@[solution_function]
def build_model (basis : BuildBasis) (attempt_id : String) : BuildModelSolution where
  publication :=
    read_model_inputs basis fun active =>
      compile_model basis active fun candidate =>
        commit_model_templates_and_applied_hashes attempt_id basis candidate
  complete := fun outcome persist =>
    let recorded := record_build_outcome attempt_id outcome persist
    reply recorded

end Solution

def publication_graph (basis : BuildBasis) (attempt_id : String) : BuildModelCommand → Graph BuildStep Access
  | .build_model => (Solution.build_model basis attempt_id).publication

def run_build_model (basis : BuildBasis) (attempt_id : String)
    (perform : {output : Type} → BuildStep output → StepResult output)
    (persist : PersistBuildRecords) : execution_contract.output :=
  let observe := fun {output : Type} (endpoint : BuildStep output) =>
    let step := perform endpoint
    (⟨step.result, step.warnings, []⟩ : Observation output (CallError BuildFailure) ManifestWarning Access)
  let solution := Solution.build_model basis attempt_id
  let outcome := solution.publication.run observe
  solution.complete outcome persist

end ModelCompiler
