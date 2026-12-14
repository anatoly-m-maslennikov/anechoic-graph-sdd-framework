import BehaviorTraits.prove_any_declared_idempotency
import BehaviorTraits.classify_invalid_input_and_internal_errors

open FormalSpec

-- An equivalent replace command sets the same value in the observed state.
def replace_value : Idempotency Nat where
  State := Nat
  Observed := Nat
  equivalent_requests := Eq
  same_request := fun _ => rfl
  observe := id
  apply_request := fun _ input => input
  repeat_preserves_state := by
    intro initial first later same
    exact same.symm

def replace_contract : ExecutionContract String where
  input := Nat
  output := Report Empty String
  side_effects := ["replace value"]
  traits := [replace_value.guarantee]

def replace_contract_guarantees : ContractGuarantees replace_contract Empty String where
  output_is_report := rfl
  errors := {
    invalid_input := fun error => error.elim
    classify := fun error => error.elim
    invalid_http := by intro error; cases error
    internal_http := by intro error; cases error
  }
