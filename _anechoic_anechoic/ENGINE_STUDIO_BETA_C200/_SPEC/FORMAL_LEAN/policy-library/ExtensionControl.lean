import FormalSpecBackend
import FixtureTrait

open FormalSpec

def rejects_empty : RejectsEmptyCommand String where
  render := id
  admits := fun input => !input.isEmpty
  refuses_empty := by
    intro input empty
    have same : input = "" := empty
    subst input
    rfl

def plain_contract : ExecutionContract String where
  input := String
  output := Report String String
  side_effects := []

def text_contract : ExecutionContract String :=
  { plain_contract with traits := [rejects_empty.guarantee] }

#guard plain_contract.traits.isEmpty
#guard text_contract.traits.length == 1
