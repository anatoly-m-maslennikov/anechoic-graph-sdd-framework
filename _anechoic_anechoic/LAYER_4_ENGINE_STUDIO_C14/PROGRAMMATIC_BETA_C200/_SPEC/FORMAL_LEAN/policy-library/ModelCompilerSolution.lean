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

structure ActiveInputs (basis : BuildBasis) where
  manifests : List String
  observed_input_hash : String
  input_matches : observed_input_hash = basis.active_input_hash

inductive PublicationScope where
  | model_and_hashes | hashes_only
  deriving DecidableEq

def BuildBasis.publication_scope (basis : BuildBasis) (candidate : ValidatedCandidate) : Option PublicationScope :=
  if basis.published == some candidate then none
  else if basis.published.any (fun prior =>
    prior.model_hash == candidate.model_hash && prior.templates_hash == candidate.templates_hash) then
    some .hashes_only
  else some .model_and_hashes

-- The adapter confirms the exact build and the writes it was asked to commit.
structure PublicationReceipt (attempt_id : String) (basis : BuildBasis) (candidate : ValidatedCandidate)
    (scope : PublicationScope) where
  committed_attempt_id : String
  committed_basis : BuildBasis
  committed_candidate : ValidatedCandidate
  committed_scope : PublicationScope
  commit_id : String
  attempt_matches : committed_attempt_id = attempt_id
  basis_matches : committed_basis = basis
  candidate_matches : committed_candidate = candidate
  scope_matches : committed_scope = scope
  commit_id_present : commit_id ≠ ""

structure StepResult (output : Type) where
  result : Except (Errors (CallError BuildFailure)) output
  warnings : List ManifestWarning

-- Compile validates the effective Model even when no Project Manifests are active.
inductive Endpoint : Type → Type where
  | read_model_inputs (basis : BuildBasis) : Endpoint (ActiveInputs basis)
  | compile (basis : BuildBasis) (active : ActiveInputs basis) : Endpoint ValidatedCandidate
  | publish (attempt_id : String) (basis : BuildBasis) (candidate : ValidatedCandidate) (scope : PublicationScope) :
      Endpoint (PublicationReceipt attempt_id basis candidate scope)

def Endpoint.required_reads : Endpoint output → List Access
  | .read_model_inputs _ => [.db "atom_processor.mrt_atoms" .ro]
  | _ => []

def applied_hash_effects : List Access := [.db "canon.ops_canon_applied" .rw]

def publication_effects : List Access :=
  [.db "canon.mrt_model" .rw, .db "canon.mrt_resolved_templates" .rw] ++ applied_hash_effects

def PublicationScope.effects : PublicationScope → List Access
  | .model_and_hashes => publication_effects
  | .hashes_only => applied_hash_effects

def Endpoint.mechanisms : Endpoint output → List OperationMechanism
  | .publish _ _ _ _ => [.completion_event, .native_db_abort]
  | _ => [.completion_event]

def Endpoint.effects_on_success : Endpoint output → List Access
  | .publish _ _ _ scope => scope.effects
  | _ => []

def build_model (basis : BuildBasis) (attempt_id : String) : RebuildCommand → Graph Endpoint Access
  | .rebuild_model =>
    .call (.read_model_inputs basis) fun active =>
      .call (.compile basis active) fun candidate =>
        match basis.publication_scope candidate with
        | none => .finish []
        | some scope => .call (.publish attempt_id basis candidate scope) fun _ =>
          .finish scope.effects

-- Run the build once. Record the terminal build result before replying.
def run_rebuild_model (basis : BuildBasis) (attempt_id : String)
    (perform : {output : Type} → Endpoint output → StepResult output)
    (persist : (records : BuildRecords) → Except RecordingError (RecordingReceipt records)) : rebuild_model.output :=
  let observe := fun {output : Type} (endpoint : Endpoint output) =>
    let step := perform endpoint
    (⟨step.result, step.warnings, []⟩ : Observation output (CallError BuildFailure) ManifestWarning Access)
  (record_build_outcome attempt_id ((build_model basis attempt_id .rebuild_model).run observe) persist).to_reply

end ModelCompiler
