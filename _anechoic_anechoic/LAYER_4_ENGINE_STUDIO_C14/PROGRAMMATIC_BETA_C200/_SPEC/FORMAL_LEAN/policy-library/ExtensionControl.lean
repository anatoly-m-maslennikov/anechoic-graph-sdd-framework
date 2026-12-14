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

def plain_contract : ApiContract String where
  input := String
  output := Report String String
  side_effects := []

def text_contract : ApiContract String :=
  { plain_contract with guarantees := [rejects_empty.guarantee] }

#guard plain_contract.guarantees.isEmpty
#guard text_contract.guarantees.length == 1
