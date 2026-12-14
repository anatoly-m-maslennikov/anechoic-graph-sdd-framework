import ModelCompilerSolution
import BehaviorTraits.declare_calls_and_effects
import BehaviorTraits.confirm_effects_before_reporting_success

open FormalSpec ModelCompiler

theorem solution_respects_boundary (basis : BuildBasis) :
    (rebuild_model basis .rebuild_model).respects
      (fun {_} call => call.capability ∈ boundaries.allowed_calls) (fun _ => True) := by
  simp [rebuild_model, Graph.respects, Endpoint.capability, boundaries]
  intro candidate
  cases candidate <;> simp [Graph.respects]

theorem solution_respects_db_scope (basis : BuildBasis) :
    (rebuild_model basis .rebuild_model).respects
      (fun {_} call =>
        (∀ table ∈ call.required_reads, table ∈ boundaries.read_via_db_adapter_ro) ∧
        (∀ table ∈ call.required_writes, table ∈ boundaries.write_via_db_adapter_rw))
      (fun _ => True) := by
  simp [rebuild_model, Graph.respects, Endpoint.required_reads, Endpoint.required_writes, boundaries]
  intro candidate
  cases candidate <;> simp [Graph.respects]

theorem solution_respects_contract_effects (basis : BuildBasis) :
    (rebuild_model basis .rebuild_model).respects
      (fun {_} (_ : Endpoint _) => True)
      (fun effect => effect ∈ rebuild_model_contract.side_effects) := by
  simp [rebuild_model, Graph.respects]
  intro candidate
  cases candidate <;> simp [Graph.respects, rebuild_model_contract]

theorem solution_uses_contract_input :
    rebuild_model_contract.input = RebuildCommand := rfl

theorem solution_uses_contract_output :
    rebuild_model_contract.output = Report BuildError ManifestWarning := rfl

theorem solution_requires_commit_evidence (basis : BuildBasis) :
    (rebuild_model basis .rebuild_model).has_effect_evidence
      (fun {_} call => call.effects_on_success) [] := by
  simp [rebuild_model, Graph.has_effect_evidence, Endpoint.effects_on_success]
  intro candidate
  cases candidate <;> simp [Graph.has_effect_evidence]

theorem input_error_policy (reason : String) :
    (BuildError.invalid_input reason).classify.http = (400, "invalid_input") := rfl

theorem internal_error_policy (error : BuildError)
    (internal : ∀ reason, error ≠ .invalid_input reason) :
    error.classify.http = (500, "internal_error") := by
  cases error with
  | invalid_input reason => exact False.elim (internal reason rfl)
  | _ => rfl

private inductive BuildProgress where
  | needs_read
  | needs_compile
  | needs_publish
  | no_project_input
  | committed

-- The observable success policy allows a no-op only after the compiler reports
-- no Project input. A candidate requires a commit before returning success.
private def completes_real_work : BuildProgress → Graph Endpoint SideEffect → Prop
  | .needs_read, .call (.read_model_inputs _) next =>
      ∀ staged, completes_real_work .needs_compile (next staged)
  | .needs_compile, .call (.compile _ _) next =>
      completes_real_work .no_project_input (next none) ∧
      ∀ candidate, completes_real_work .needs_publish (next (some candidate))
  | .needs_publish, .call (.publish _ _) next =>
      ∀ receipt, completes_real_work .committed (next receipt)
  | .no_project_input, .finish effects => effects = []
  | .committed, .finish effects => effects = [.write_new_model_to_db]
  | _, _ => False

def required_model_completion : Graph Endpoint SideEffect → Prop :=
  completes_real_work .needs_read

theorem solution_success_is_real (basis : BuildBasis) :
    required_model_completion (rebuild_model basis .rebuild_model) := by
  simp [required_model_completion, rebuild_model, completes_real_work]
