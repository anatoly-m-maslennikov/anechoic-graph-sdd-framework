import FormalSpecBackend

-- An independent fixture module for the policy extension check.
structure RejectsEmptyCommand (Input : Type) : Type 1 where
  render : Input → String
  admits : Input → Bool
  refuses_empty : ∀ input, render input = "" → admits input = false

def RejectsEmptyCommand.guarantee (claim : RejectsEmptyCommand Input) : FormalSpec.Guarantee Input :=
  ⟨RejectsEmptyCommand, claim⟩
