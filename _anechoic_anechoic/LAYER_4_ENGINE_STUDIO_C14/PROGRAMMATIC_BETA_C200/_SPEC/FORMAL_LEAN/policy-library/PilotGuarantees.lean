import SpecConsistency

open FormalSpec ModelCompiler

def compiler_error_policy : ErrorPolicy BuildError where
  invalid_input := fun error => ∃ reason, error = .invalid_input reason
  classify := BuildError.classify
  invalid_http := by
    intro error invalid
    rcases invalid with ⟨reason, rfl⟩
    exact input_error_policy reason
  internal_http := by
    intro error internal
    exact internal_error_policy error (fun reason same => internal ⟨reason, same⟩)

def model_compiler_guarantees (basis : BuildBasis) :
    SolutionGuarantees rebuild_model_contract (rebuild_model basis) BuildError ManifestWarning where
  output_is_report := solution_uses_contract_output
  errors := compiler_error_policy
  permits_call := fun {_} endpoint =>
    endpoint.capability ∈ boundaries.allowed_calls ∧
    (∀ table ∈ endpoint.required_reads, table ∈ boundaries.read_via_db_adapter_ro) ∧
    (∀ table ∈ endpoint.required_writes, table ∈ boundaries.write_via_db_adapter_rw)
  mechanisms := fun {_} endpoint => endpoint.mechanisms
  effects_on_success := fun {_} endpoint => endpoint.effects_on_success
  completed_work := required_model_completion
  respects_boundaries_and_effects := by
    intro command
    cases command
    simp [rebuild_model, Graph.respects, Endpoint.capability, Endpoint.required_reads,
      Endpoint.required_writes, Endpoint.effects_on_success, boundaries, rebuild_model_contract]
    intro candidate
    cases candidate <;> simp [Graph.respects]
  respects_operation_mechanisms := by
    intro command
    cases command
    simp [rebuild_model, Graph.respects, Endpoint.mechanisms, permits_without_application_rollback,
      permits_without_elapsed_timeout]
    intro candidate
    cases candidate <;> simp [Graph.respects]
  has_confirmed_effects := by
    intro command
    cases command
    exact solution_requires_commit_evidence basis
  confirms_success := by
    intro command
    cases command
    exact solution_success_is_real basis

#guard rebuild_model_contract.guarantees.isEmpty
