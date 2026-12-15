import ModelCompilerRecords
import BehaviorTraits.deliver_every_failure_to_the_caller

namespace ModelCompiler

open FormalSpec

structure ValidatedCandidate where
  model_hash : String
  templates_hash : String
  applied_hashes : List (String × String)
  deriving BEq

-- Runtime supplies this basis for the invocation.
structure BuildBasis where
  project : String
  active_input_hash : String
  canonical_model_hash : String
  published : Option ValidatedCandidate := none

abbrev ActiveInputs := List String

-- The adapter must supply a confirmed commit for this exact build.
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

-- Compile validates the effective Model even when no Project Manifests are active.
inductive Endpoint : Type → Type where
  | read_model_inputs (basis : BuildBasis) : Endpoint ActiveInputs
  | compile (basis : BuildBasis) (active : ActiveInputs) : Endpoint ValidatedCandidate
  | publish (attempt_id : String) (basis : BuildBasis) (candidate : ValidatedCandidate) :
      Endpoint (PublicationReceipt attempt_id basis candidate)

def Endpoint.required_reads : Endpoint output → List Access
  | .read_model_inputs _ => [.db "atom_processor.mrt_atoms" .ro]
  | _ => []

def publication_effects : List Access :=
  [.db "canon.mrt_model" .rw, .db "canon.mrt_resolved_templates" .rw, .db "canon.ops_canon_applied" .rw]

def Endpoint.mechanisms : Endpoint output → List OperationMechanism
  | .publish _ _ _ => [.completion_event, .native_db_abort]
  | _ => [.completion_event]

def Endpoint.effects_on_success : Endpoint output → List Access
  | .publish _ _ _ => publication_effects
  | _ => []

def build_model (basis : BuildBasis) (attempt_id : String) : RebuildCommand → Graph Endpoint Access
  | .rebuild_model =>
    .call (.read_model_inputs basis) fun active =>
      .call (.compile basis active) fun candidate =>
        if basis.published == some candidate then .finish []
        else .call (.publish attempt_id basis candidate) fun _ =>
          .finish publication_effects

-- Run the build once. Record the terminal build result before replying.
def run_rebuild_model (basis : BuildBasis) (attempt_id : String)
    (perform : {output : Type} → Endpoint output → StepResult output)
    (persist : (records : BuildRecords) → Except RecordingError (RecordingReceipt records)) : rebuild_model.output :=
  let observe := fun {output : Type} (endpoint : Endpoint output) =>
    let step := perform endpoint
    (⟨step.result, step.warnings, []⟩ : Observation output (CallError BuildFailure) ManifestWarning Access)
  (record_build_outcome attempt_id ((build_model basis attempt_id .rebuild_model).run observe) persist).to_reply

end ModelCompiler
