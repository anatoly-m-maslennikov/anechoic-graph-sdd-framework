import ModelCompilerRecords
import BehaviorTraits.deliver_every_failure_to_the_caller

namespace ModelCompiler

open FormalSpec

-- Runtime supplies this basis for the invocation.
structure BuildBasis where
  project : String
  staged_snapshot : String
  canonical_model_hash : String

abbrev StagedInputs := List String

structure ValidatedCandidate where
  model_hash : String
  templates_hash : String
  applied_hashes : List (String × String)

-- The adapter must supply a confirmed commit for this exact build.
structure PublicationReceipt (basis : BuildBasis) (candidate : ValidatedCandidate) where
  committed_basis : BuildBasis
  committed_candidate : ValidatedCandidate
  commit_id : String
  basis_matches : committed_basis = basis
  candidate_matches : committed_candidate = candidate
  commit_id_present : commit_id ≠ ""

-- Each Endpoint reports its errors and warnings to the shared graph runner.
-- Compile may return none for no Project input. All inputs refused is an error.
-- Publish returns a receipt only after a confirmed transaction commit.
inductive Endpoint : Type → Type where
  | read_model_inputs (basis : BuildBasis) : Endpoint StagedInputs
  | compile (basis : BuildBasis) (staged : StagedInputs) : Endpoint (Option ValidatedCandidate)
  | publish (basis : BuildBasis) (candidate : ValidatedCandidate) : Endpoint (PublicationReceipt basis candidate)

def Endpoint.capability : Endpoint output → Capability
  | .read_model_inputs _ => .read_model_inputs
  | .compile _ _ => .compile_model
  | .publish _ _ => .publish_model

def Endpoint.required_reads : Endpoint output → List String
  | .read_model_inputs _ => ["atom_processor.mrt_atoms"]
  | _ => []

def Endpoint.required_writes : Endpoint output → List String
  | .publish _ _ => ["canon.mrt_model", "canon.mrt_resolved_templates", "canon.ops_canon_applied"]
  | _ => []

def Endpoint.mechanisms : Endpoint output → List OperationMechanism
  | .publish _ _ => [.completion_event, .native_db_abort]
  | _ => [.completion_event]

def Endpoint.effects_on_success : Endpoint output → List SideEffect
  | .publish _ _ => [.write_new_model_to_db]
  | _ => []

def rebuild_model (basis : BuildBasis) : RebuildCommand → Graph Endpoint SideEffect
  | .rebuild_model =>
    .call (.read_model_inputs basis) fun staged =>
      .call (.compile basis staged) fun
        | none => .finish []
        | some candidate =>
          .call (.publish basis candidate) fun _ =>
            .finish [.write_new_model_to_db]

-- Run the build once. Record the terminal build result before replying.
def run_rebuild_model (basis : BuildBasis) (attempt_id : String)
    (perform : {output : Type} → Endpoint output → Observation output (CallError BuildFailure) ManifestWarning SideEffect)
    (persist : (records : BuildRecords) → Except RecordingError (RecordingReceipt records)) :
    Execution (CallError BuildFailure) ManifestWarning SideEffect :=
  record_build_outcome attempt_id ((rebuild_model basis .rebuild_model).run perform) persist

end ModelCompiler
