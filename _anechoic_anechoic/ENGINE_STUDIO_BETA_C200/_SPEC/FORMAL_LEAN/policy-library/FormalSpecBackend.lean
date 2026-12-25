namespace FormalSpec

inductive CallerScope where
  | any
  | only (components : List String)

def CallerScope.permits : CallerScope → String → Bool
  | .any, _ => true
  | .only components, caller => components.contains caller

inductive AccessMode where
  | ro | rw
  deriving DecidableEq

inductive DatabaseRequestEffect where
  | create_database
  | commit_transaction
  deriving DecidableEq

inductive Access where
  | db (table : String) (mode : AccessMode)
  deriving DecidableEq

-- A guarantee carries the selected trait's type and its evidence.
structure Guarantee (Input : Type) where
  trait : Type → Type 1
  evidence : trait Input

structure ExecutionContract (Effect : Type) where
  side_effects : List Effect
  input : Type
  output : Type
  caller : CallerScope := .any
  access : List Access := []
  traits : List (Guarantee input) := []

inductive OperationMechanism where
  | completion_event
  | cancellation
  | native_db_abort
  | application_compensation
  | elapsed_operation_deadline
  | compare_previous_publication
  | compare_current_state
  deriving DecidableEq

structure Report (Error Warning : Type) where
  errors : List Error
  warnings : List Warning

structure Errors (Error : Type) where
  first : Error
  rest : List Error := []

def Errors.to_list (errors : Errors Error) : List Error := errors.first :: errors.rest

inductive CallReply (Error Warning Effect : Type) where
  | done (effects : List Effect) (warnings : List Warning)
  | failed (errors : Errors Error) (effects : List Effect) (warnings : List Warning)

namespace Api

inductive Caller where
  | component (name : String)
  | external (name : String)
  deriving DecidableEq

inductive CallerRule where
  | any_component
  | only (callers : List Caller)

def CallerRule.permits (rule : CallerRule) (caller : Caller) : Bool :=
  match rule, caller with
  | .any_component, .component name => !name.trimAscii.isEmpty
  | .any_component, .external _ => false
  | .only callers, caller => callers.contains caller

structure Failure where
  code : String
  diagnostic : String

structure Warning where
  diagnostic : String
  source : Option String := none

inductive Completion where
  | done

inductive Result (Error : Type) where
  | success
  | fail (errors : Errors Error)

structure Reply (Error Warning : Type) where
  status : Completion := .done
  result : Result Error
  warnings : List Warning := []

structure Trait (Output : Type) where
  name : String
  guarantee : Guarantee Output

end Api

structure Observation (Value Error Warning Effect : Type) where
  result : Except (Errors Error) Value
  warnings : List Warning
  confirmed_effects : List Effect := []

inductive Graph (Endpoint : Type → Type u) (Effect : Type) : Type (max 1 u) where
  | call {output : Type} (endpoint : Endpoint output) (next : output → Graph Endpoint Effect)
  | finish (confirmed_effects : List Effect)

structure Execution (Error Warning Effect : Type) where
  reply : Report Error Warning
  confirmed_effects : List Effect

end FormalSpec
