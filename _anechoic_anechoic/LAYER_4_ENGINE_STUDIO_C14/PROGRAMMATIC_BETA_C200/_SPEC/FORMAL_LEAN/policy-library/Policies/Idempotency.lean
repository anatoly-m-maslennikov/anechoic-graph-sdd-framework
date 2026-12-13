import FormalSpecBackend

namespace FormalSpec

-- An opt-in claim names the operation and the part of state being compared.
structure Idempotency (Input : Type) where
  State : Type
  Observed : Type
  equivalent_requests : Input → Input → Prop
  same_request : ∀ input, equivalent_requests input input
  observe : State → Observed
  apply_request : State → Input → State
  repeat_preserves_state : ∀ initial first later,
    equivalent_requests first later →
    observe (apply_request (apply_request initial first) later) =
      observe (apply_request initial first)

def Idempotency.guarantee (claim : Idempotency Input) : Guarantee Input :=
  ⟨Idempotency, claim⟩

end FormalSpec
