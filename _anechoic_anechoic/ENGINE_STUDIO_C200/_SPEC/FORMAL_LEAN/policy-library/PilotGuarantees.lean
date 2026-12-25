import SpecConsistency
import BehaviorTraits.preserve_native_database_transaction_abort
import BehaviorTraits.settle_operations_without_elapsed_deadlines
import BehaviorTraits.complete_every_solution_branch
import BehaviorTraits.build_on_runtime_triggers

open FormalSpec ModelCompiler

-- The Model Engine explicitly adopts these Solution traits.
structure SolutionGuarantees
    {Endpoint : Type → Type} {Effect : Type}
    (contract : ExecutionContract Effect) (solution : contract.input → Graph Endpoint Effect)
    (Error Warning : Type) where
  output_is_reply : contract.output = CallReply Error Warning Effect
  errors : ErrorPolicy Error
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
      permits_without_application_rollback mechanism ∧ permits_without_elapsed_timeout mechanism ∧
        permits_builder_mechanism mechanism)
    (fun _ => True)
  has_confirmed_effects : ∀ input, (solution input).has_effect_evidence
    (fun {_} call => effects_on_success call) []
  confirms_success : ∀ input, completed_work (solution input)

theorem SolutionGuarantees.complete_control_flow
    (_guarantees : SolutionGuarantees (Endpoint := Endpoint) contract solution Error Warning)
    (input : contract.input) : (solution input).has_terminal_on_every_branch :=
  (solution input).all_branches_have_a_terminal

def model_compiler_guarantees (basis : BuildBasis) (attempt_id : String) :
    SolutionGuarantees execution_contract (publication_graph basis attempt_id) (CallError BuildFailure) ManifestWarning where
  output_is_reply := solution_uses_contract_output
  errors := CallError.policy
  permits_call := fun {_} endpoint => ∀ read ∈ endpoint.required_reads, read ∈ execution_contract.access
  mechanisms := fun {_} endpoint => endpoint.mechanisms
  effects_on_success := fun {_} endpoint => endpoint.effects_on_success
  completed_work := required_model_completion
  respects_boundaries_and_effects := by
    intro command
    cases command
    simp [publication_graph, Solution.build_model, read_model_inputs, compile_model,
      commit_model_templates_and_applied_hashes, Graph.respects, BuildStep.required_reads, BuildStep.effects_on_success,
      execution_contract, publication_effects, Contract.access, Api.Access.database_reads,
      Api.SideEffects.database_writes]
  respects_operation_mechanisms := by
    intro command
    cases command
    simp [publication_graph, Solution.build_model, read_model_inputs, compile_model,
      commit_model_templates_and_applied_hashes, Graph.respects, BuildStep.mechanisms, permits_without_application_rollback,
      permits_without_elapsed_timeout, permits_builder_mechanism]
  has_confirmed_effects := by
    intro command
    cases command
    exact solution_requires_commit_evidence basis attempt_id
  confirms_success := by
    intro command
    cases command
    exact solution_success_is_real basis attempt_id

#guard execution_contract.traits.length == 2
