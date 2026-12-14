import ModelCompilerSolution
import BehaviorTraits.declare_calls_and_effects
import BehaviorTraits.confirm_effects_before_reporting_success

open FormalSpec ModelCompiler

theorem recorder_respects_contract (has_compile_issues : Bool) :
    ∀ write ∈ record_effects has_compile_issues, write ∈ rebuild_model.side_effects := by
  cases has_compile_issues <;> simp [record_effects, rebuild_model, Contract.access, Api.SideEffects.database_writes]

theorem solution_respects_db_scope (basis : BuildBasis) :
    (build_model basis .rebuild_model).respects
      (fun {_} call => ∀ read ∈ call.required_reads, read ∈ rebuild_model.access)
      (fun _ => True) := by
  simp [build_model, Graph.respects, Endpoint.required_reads, rebuild_model,
    Contract.access, Api.Access.database_reads]
  intro candidate
  cases candidate <;> simp [Graph.respects]

theorem solution_respects_contract_effects (basis : BuildBasis) :
    (build_model basis .rebuild_model).respects
      (fun {_} (_ : Endpoint _) => True)
      (fun effect => effect ∈ rebuild_model.side_effects) := by
  simp [build_model, Graph.respects]
  intro candidate
  cases candidate <;> simp [Graph.respects, rebuild_model, publication_effects,
    Contract.access, Api.SideEffects.database_writes]

theorem solution_uses_contract_input :
    rebuild_model.input = RebuildCommand := rfl

theorem solution_uses_contract_output :
    rebuild_model.output = CallReply (CallError BuildFailure) ManifestWarning Access := rfl

theorem solution_requires_commit_evidence (basis : BuildBasis) :
    (build_model basis .rebuild_model).has_effect_evidence
      (fun {_} call => call.effects_on_success) [] := by
  simp [build_model, Graph.has_effect_evidence, Endpoint.effects_on_success]
  intro candidate
  cases candidate <;> simp [Graph.has_effect_evidence]

private inductive BuildProgress where
  | needs_read
  | needs_compile
  | needs_publish
  | no_project_input
  | committed

-- The observable success policy allows a no-op only after the compiler reports
-- no Project input. A candidate requires a commit before returning success.
private def completes_real_work : BuildProgress → Graph Endpoint Access → Prop
  | .needs_read, .call (.read_model_inputs _) next =>
      ∀ staged, completes_real_work .needs_compile (next staged)
  | .needs_compile, .call (.compile _ _) next =>
      completes_real_work .no_project_input (next none) ∧
      ∀ candidate, completes_real_work .needs_publish (next (some candidate))
  | .needs_publish, .call (.publish _ _) next =>
      ∀ receipt, completes_real_work .committed (next receipt)
  | .no_project_input, .finish effects => effects = []
  | .committed, .finish effects => effects = publication_effects
  | _, _ => False

def required_model_completion : Graph Endpoint Access → Prop :=
  completes_real_work .needs_read

theorem solution_success_is_real (basis : BuildBasis) :
    required_model_completion (build_model basis .rebuild_model) := by
  simp [required_model_completion, build_model, completes_real_work]
