namespace FormalSpec

inductive CallerScope where
  | any
  | only (components : List String)

def CallerScope.permits : CallerScope → String → Bool
  | .any, _ => true
  | .only components, caller => components.contains caller

structure DbBoundary (Capability : Type) where
  caller : CallerScope
  allowed_calls : List Capability
  read_via_db_adapter_ro : List String
  write_via_db_adapter_rw : List String

-- A guarantee carries the selected trait's type and its evidence.
structure Guarantee (Input : Type) where
  trait : Type → Type 1
  evidence : trait Input

structure ApiContract (Effect : Type) where
  input : Type
  output : Type
  side_effects : List Effect
  guarantees : List (Guarantee input) := []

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

end FormalSpec
