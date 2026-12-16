import ModelCompilerSolution
import BehaviorTraits.declare_calls_and_effects
import BehaviorTraits.confirm_effects_before_reporting_success

open FormalSpec ModelCompiler

theorem recorder_respects_contract (has_compile_issues : Bool) :
    ∀ write ∈ record_effects has_compile_issues, write ∈ rebuild_model.side_effects := by
  cases has_compile_issues <;> simp [record_effects, rebuild_model, Contract.access, Api.SideEffects.database_writes]

theorem publication_scope_respects_contract (scope : PublicationScope) :
    ∀ write ∈ scope.effects, write ∈ rebuild_model.side_effects := by
  cases scope <;> simp [PublicationScope.effects, publication_effects, applied_hash_effects,
    rebuild_model, Contract.access, Api.SideEffects.database_writes]

theorem solution_respects_db_scope (basis : BuildBasis) (attempt_id : String) :
    (build_model basis attempt_id .rebuild_model).respects
      (fun {_} call => ∀ read ∈ call.required_reads, read ∈ rebuild_model.access)
      (fun _ => True) := by
  simp [build_model, Graph.respects, Endpoint.required_reads, rebuild_model,
    Contract.access, Api.Access.database_reads]
  intro _ candidate
  split <;> simp [Graph.respects]

theorem solution_respects_contract_effects (basis : BuildBasis) (attempt_id : String) :
    (build_model basis attempt_id .rebuild_model).respects
      (fun {_} (_ : Endpoint _) => True)
      (fun effect => effect ∈ rebuild_model.side_effects) := by
  simp [build_model, Graph.respects]
  intro _ candidate
  split
  · simp [Graph.respects]
  · simp only [Graph.respects, true_and]
    intro _ effect allowed
    exact publication_scope_respects_contract _ effect allowed

theorem solution_uses_contract_input :
    rebuild_model.input = RebuildCommand := rfl

theorem solution_uses_contract_output :
    rebuild_model.output = CallReply (CallError BuildFailure) ManifestWarning Access := rfl

theorem solution_requires_commit_evidence (basis : BuildBasis) (attempt_id : String) :
    (build_model basis attempt_id .rebuild_model).has_effect_evidence
      (fun {_} call => call.effects_on_success) [] := by
  simp [build_model, Graph.has_effect_evidence, Endpoint.effects_on_success]
  intro _ candidate
  split <;> simp [Graph.has_effect_evidence]

private inductive BuildProgress where
  | needs_read
  | needs_compile
  | needs_publish (scope : PublicationScope)
  | unchanged
  | committed (scope : PublicationScope)

private def completes_real_work : BuildProgress → Graph Endpoint Access → Prop
  | .needs_read, .call (.read_model_inputs _) next =>
      ∀ active, completes_real_work .needs_compile (next active)
  | .needs_compile, .call (.compile basis _) next =>
      ∀ candidate,
        let progress := (basis.publication_scope candidate).elim .unchanged .needs_publish
        completes_real_work progress (next candidate)
  | .needs_publish expected, .call (.publish _ _ _ scope) next =>
      scope = expected ∧ ∀ receipt, completes_real_work (.committed expected) (next receipt)
  | .unchanged, .finish effects => effects = []
  | .committed scope, .finish effects => effects = scope.effects
  | _, _ => False

def required_model_completion : Graph Endpoint Access → Prop :=
  completes_real_work .needs_read

theorem solution_success_is_real (basis : BuildBasis) (attempt_id : String) :
    required_model_completion (build_model basis attempt_id .rebuild_model) := by
  simp [required_model_completion, build_model, completes_real_work]
  intro _ candidate
  split <;> simp_all [Option.elim, completes_real_work]
