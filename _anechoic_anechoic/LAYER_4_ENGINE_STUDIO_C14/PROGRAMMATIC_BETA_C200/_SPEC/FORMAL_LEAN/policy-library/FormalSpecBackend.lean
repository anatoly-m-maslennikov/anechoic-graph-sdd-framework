namespace FormalSpec

-- A guarantee carries the policy's Lean type and its evidence.
structure Guarantee (Input : Type) where
  policy : Type → Type 1
  evidence : policy Input

inductive OperationMechanism where
  | completion_event
  | cancellation
  | native_db_abort
  | application_compensation
  | elapsed_operation_deadline
  deriving DecidableEq

structure Report (Error Warning : Type) where
  errors : List Error
  warnings : List Warning

structure Errors (Error : Type) where
  first : Error
  rest : List Error := []

def Errors.to_list (errors : Errors Error) : List Error := errors.first :: errors.rest

structure Observation (Value Error Warning Effect : Type) where
  result : Except (Errors Error) Value
  warnings : List Warning
  confirmed_effects : List Effect := []

inductive Graph (Endpoint : Type → Type) (Effect : Type) where
  | call {output : Type} (endpoint : Endpoint output) (next : output → Graph Endpoint Effect)
  | finish (confirmed_effects : List Effect)

structure Execution (Error Warning Effect : Type) where
  reply : Report Error Warning
  confirmed_effects : List Effect

def Graph.run (perform : {output : Type} → Endpoint output → Observation output Error Warning Effect)
    (graph : Graph Endpoint Effect) (warnings : List Warning := [])
    (prior_effects : List Effect := []) :
    Execution Error Warning Effect :=
  match graph with
  | .finish effects => ⟨⟨[], warnings⟩, prior_effects ++ effects⟩
  | .call endpoint next =>
    let observed := perform endpoint
    let warnings := warnings ++ observed.warnings
    let effects := prior_effects ++ observed.confirmed_effects
    match observed.result with
    | .ok output => (next output).run perform warnings effects
    | .error errors => ⟨⟨errors.to_list, warnings⟩, effects⟩

end FormalSpec
