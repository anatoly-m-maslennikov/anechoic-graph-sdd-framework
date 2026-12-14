import SpecConsistency
import BehaviorTraits.preserve_native_database_transaction_abort
import BehaviorTraits.settle_operations_without_elapsed_deadlines
import BehaviorTraits.complete_every_solution_branch

open FormalSpec ModelCompiler

-- The Model Engine explicitly adopts these Solution traits.
structure SolutionGuarantees
    {Endpoint : Type → Type} {Effect : Type}
    (contract : ApiContract Effect) (solution : contract.input → Graph Endpoint Effect)
    (Error Warning : Type) extends ContractGuarantees contract Error Warning where
  permits_call : {output : Type} → Endpoint output → Prop
  mechanisms : {output : Type} → Endpoint output → List OperationMechanism
  effects_on_success : {output : Type} → Endpoint output → List Effect
  completed_work : Graph Endpoint Effect → Prop
  respects_boundaries_and_effects : ∀ input, (solution input).respects
    (fun {_} call => permits_call call ∧
      ∀ effect ∈ effects_on_success call, effect ∈ contract.side_effects)
    (fun effect => effect ∈ contract.side_effects)
  respects_operation_mechanisms : ∀ input, (solution input).respects
    (fun {_} call => ∀ mechanism ∈ mechanisms call,
      permits_without_application_rollback mechanism ∧ permits_without_elapsed_timeout mechanism)
    (fun _ => True)
  has_confirmed_effects : ∀ input, (solution input).has_effect_evidence
    (fun {_} call => effects_on_success call) []
  confirms_success : ∀ input, completed_work (solution input)

theorem SolutionGuarantees.complete_control_flow
    (_guarantees : SolutionGuarantees (Endpoint := Endpoint) contract solution Error Warning)
    (input : contract.input) : (solution input).has_terminal_on_every_branch :=
  (solution input).all_branches_have_a_terminal

def model_compiler_guarantees (basis : BuildBasis) :
    SolutionGuarantees rebuild_model_contract (rebuild_model basis) (CallError BuildFailure) ManifestWarning where
  output_is_report := solution_uses_contract_output
  errors := CallError.policy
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
      Endpoint.required_writes, Endpoint.effects_on_success, boundaries, rebuild_model_contract, reporting_contract]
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
