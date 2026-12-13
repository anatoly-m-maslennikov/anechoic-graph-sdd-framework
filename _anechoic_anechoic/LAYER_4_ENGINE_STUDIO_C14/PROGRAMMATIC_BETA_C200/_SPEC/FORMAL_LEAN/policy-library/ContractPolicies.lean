import Policies.ErrorStatus
import Policies.ErrorMapping
import Policies.ErrorDelivery
import Policies.DeclaredEffects
import Policies.ConfirmedSuccess
import Policies.Idempotency
import Policies.NoAutomaticRetry
import Policies.ApplicationRollback
import Policies.OperationTimeout
import Policies.CompleteControlFlow

namespace FormalSpec

structure ApiContract (Effect : Type) where
  input : Type
  output : Type
  side_effects : List Effect
  guarantees : List (Guarantee input) := []

-- The reply and error policy also apply to Endpoints that declare just a Contract.
structure ContractGuarantees (contract : ApiContract Effect) (Error Warning : Type) where
  output_is_report : contract.output = Report Error Warning
  errors : ErrorPolicy Error

-- Graph.run returns reported errors and stops on failure.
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

end FormalSpec
