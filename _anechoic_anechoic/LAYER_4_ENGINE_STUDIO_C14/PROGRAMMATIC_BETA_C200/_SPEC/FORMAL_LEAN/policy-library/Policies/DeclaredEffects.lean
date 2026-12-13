import FormalSpecBackend

namespace FormalSpec

def Graph.respects (permits_call : {output : Type} → Endpoint output → Prop)
    (permits_effect : Effect → Prop) : Graph Endpoint Effect → Prop
  | .finish effects => ∀ effect ∈ effects, permits_effect effect
  | .call endpoint next => permits_call endpoint ∧ ∀ output,
      (next output).respects permits_call permits_effect

end FormalSpec
