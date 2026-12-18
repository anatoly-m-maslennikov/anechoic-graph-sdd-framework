import ModelCompilerSolution
import BehaviorTraits.declare_calls_and_effects
import BehaviorTraits.confirm_effects_before_reporting_success

open FormalSpec ModelCompiler

run_cmd do
  check_solution_name ``Solution.build_model
    (Contract.build_model ⟨.unix_domain_socket, "", ""⟩).input.endpoint
  check_imports_definition ``Solution.build_model.imports

theorem solution_imports_respect_contract :
    Solution.build_model.imports.within Contract.access = true := by decide

theorem recorder_respects_contract (has_compile_issues : Bool) :
    ∀ write ∈ record_effects has_compile_issues, write ∈ execution_contract.side_effects := by
  cases has_compile_issues <;> simp [record_effects, execution_contract, Contract.access, Api.SideEffects.database_writes]

theorem solution_respects_db_scope (basis : BuildBasis) (attempt_id : String) :
    (publication_graph basis attempt_id .build_model).respects
      (fun {_} call => ∀ read ∈ call.required_reads, read ∈ execution_contract.access)
      (fun _ => True) := by
  simp [publication_graph, Solution.build_model, read_model_inputs, compile_model,
    commit_model_templates_and_applied_hashes, Graph.respects, BuildStep.required_reads, execution_contract,
    Contract.access, Api.Access.database_reads]

theorem solution_respects_contract_effects (basis : BuildBasis) (attempt_id : String) :
    (publication_graph basis attempt_id .build_model).respects
      (fun {_} (_ : BuildStep _) => True)
      (fun effect => effect ∈ execution_contract.side_effects) := by
  simp [publication_graph, Solution.build_model, read_model_inputs, compile_model,
    commit_model_templates_and_applied_hashes, Graph.respects, publication_effects, execution_contract,
    Contract.access, Api.SideEffects.database_writes]

theorem solution_uses_contract_input :
    execution_contract.input = BuildModelCommand := rfl

theorem solution_uses_contract_output :
    execution_contract.output = CallReply (CallError BuildFailure) ManifestWarning Access := rfl

theorem solution_requires_commit_evidence (basis : BuildBasis) (attempt_id : String) :
    (publication_graph basis attempt_id .build_model).has_effect_evidence
      (fun {_} call => call.effects_on_success) [] := by
  simp [publication_graph, Solution.build_model, read_model_inputs, compile_model,
    commit_model_templates_and_applied_hashes, Graph.has_effect_evidence, BuildStep.effects_on_success]

private inductive BuildProgress where
  | needs_read
  | needs_compile
  | needs_publish
  | committed

private def completes_real_work : BuildProgress → Graph BuildStep Access → Prop
  | .needs_read, .call (.read_model_inputs _) next =>
      ∀ active, completes_real_work .needs_compile (next active)
  | .needs_compile, .call (.compile _ _) next =>
      ∀ candidate, completes_real_work .needs_publish (next candidate)
  | .needs_publish, .call (.publish _ _ _) next =>
      ∀ receipt, completes_real_work .committed (next receipt)
  | .committed, .finish effects => effects = publication_effects
  | _, _ => False

def required_model_completion : Graph BuildStep Access → Prop :=
  completes_real_work .needs_read

theorem solution_success_is_real (basis : BuildBasis) (attempt_id : String) :
    required_model_completion (publication_graph basis attempt_id .build_model) := by
  simp [required_model_completion, publication_graph, Solution.build_model, read_model_inputs,
    compile_model, commit_model_templates_and_applied_hashes, completes_real_work]
