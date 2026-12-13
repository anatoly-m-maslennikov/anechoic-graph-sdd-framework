import ContractPolicies
import FixturePolicy

open FormalSpec

def rejects_empty : RejectsEmptyCommand String where
  render := id
  admits := fun input => !input.isEmpty
  refuses_empty := by
    intro input empty
    have same : input = "" := empty
    subst input
    rfl

def text_contract : ApiContract String where
  input := String
  output := Report String String
  side_effects := []
  guarantees := [rejects_empty.guarantee]

#guard text_contract.guarantees.length == 1
